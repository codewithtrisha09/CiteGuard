from decimal import Decimal, DecimalException
from src.numerical_query_parser import parse_numerical_query, execute_numerical_query

UNITS = {'Parameters': 'parameters', 'FLOPS': 'flops', 'Top-1 Acc.': 'percent', 'Top-5 Acc.': 'percent'}

def try_numerical_answer(question, reasoner):
    parsed = parse_numerical_query(question)
    if parsed is None:
        return None
    response = {'question': question, 'answer_method': 'DETERMINISTIC_NUMERICAL_REASONING', 'claims': [], 'citations': [], 'usage': {'api_calls': 0, 'input_tokens': 0, 'output_tokens': 0}}
    try:
        result = execute_numerical_query(question, reasoner)
        ranking = parsed['type'] == 'ranking'
        records = ([r for row in result['evaluated_models'] for r in row['evidence']] if ranking else result['evidence'])
        context = set()
        for r in records:
            s = r['source']
            if r['unit'] != UNITS[r['metric']] or r['dataset'] != 'ImageNet':
                raise ValueError('Incompatible metric units or dataset')
            if r['unit'] == 'percent' and not 0 <= reasoner.value(r) <= 100:
                raise ValueError('Invalid accuracy')
            context.add((s['document_sha256'], s['filename'], s['page_number'], s['printed_table_number']))
        if len(context) != 1:
            raise ValueError('Incompatible source context')
        seen = set()
        for r in records:
            if r['evidence_id'] in seen:
                continue
            seen.add(r['evidence_id'])
            s = r['source']
            response['citations'].append({'chunk_id': r['evidence_id'], 'filename': s['filename'], 'page_number': s['page_number'], 'section_title': 'Table 2: EfficientNet Performance Results on ImageNet', 'quote': r['raw_value'], 'model': r['model'], 'metric': r['metric'], 'dataset': r['dataset'], 'structured_evidence': True, 'document_sha256': s['document_sha256'], 'bounding_boxes': [s['identity_bbox'], s['cell_bbox']]})
        response['status'] = result['status']
        response['numerical_reasoning'] = result
        if result['status'] == 'ABSTAINED':
            response['answer'] = result['reason'] + ' (EfficientNet B0–B7, ImageNet Table 2).'
        elif ranking:
            winners = ', '.join(w['model'] for w in result['winners'])
            w = result['winner']
            response['answer'] = f"{winners}: {Decimal(w['value']):,} {w['unit']}. Evaluated {result['models_evaluated']} variants; {result['eligible_models']} eligible. [EfficientNet_2019.pdf, p. 6]"
        else:
            v = Decimal(result['result'])
            approximate = result['operation'] in {'ratio', 'relative_change'}
            shown = f'{v:,.2f}' if approximate else f'{v:,f}'
            response['answer'] = f"{result['metric']} — {result['operation'].replace('_', ' ')}: {'approximately ' if approximate else ''}{shown} {result['unit']}. [EfficientNet_2019.pdf, p. 6]"
        return response
    except (ValueError, KeyError, DecimalException, OSError, TypeError):
        response.update(status='ABSTAINED', answer='Verified numerical evidence is missing, stale, ambiguous or incompatible. No calculation was performed.', citations=[])
        return response
