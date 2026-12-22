"""Audit a normalized Figma snapshot. Does not connect to Figma or inspect pixels."""
import argparse
import json
from pathlib import Path


def audit(snapshot, manifest):
    errors = []
    nodes, ancestors, usable = {}, {}, {}

    def walk(node, parents=(), inherited_visible=True, inherited_opacity=1, inherited_locked=False):
        key = node.get('id')
        if not key or key in nodes:
            errors.append('ID ausente ou duplicado na árvore: ' + str(key))
        nodes[key] = node
        ancestors[key] = parents
        visible = inherited_visible and node.get('visible', True)
        opacity = inherited_opacity * node.get('opacity', 1)
        locked = inherited_locked or node.get('locked', False)
        usable[key] = visible and opacity > 0 and not locked and node.get('width', 0) > 0 and node.get('height', 0) > 0
        for child in node.get('children', []):
            walk(child, parents + (key,), visible, opacity, locked)

    root = snapshot.get('root', {})
    walk(root)
    if root.get('type') != 'FRAME':
        errors.append('Raiz não é FRAME.')
    if not manifest.get('frameId') or root.get('id') != manifest.get('frameId'):
        errors.append('Frame diferente do manifesto.')
    for dimension in ('width', 'height'):
        wanted = manifest.get(dimension)
        if not isinstance(wanted, (float, int)) or wanted <= 0 or abs(root.get(dimension, 0) - wanted) > .1:
            errors.append('Dimensão incorreta: ' + dimension)

    text_ids = []
    for item in manifest.get('texts', []):
        role = item.get('role', 'texto')
        ids = item.get('ids', [])
        if not ids or not isinstance(item.get('expected'), str):
            errors.append('Texto sem IDs/conteúdo esperado: ' + role)
            continue
        text_ids.extend(ids)
        selected = [nodes.get(key, {}) for key in ids]
        if any(n.get('type') != 'TEXT' for n in selected):
            errors.append('Texto não nativo ou ausente: ' + role)
        if any(not usable.get(key, False) for key in ids):
            errors.append('Texto invisível, bloqueado ou sem área: ' + role)
        if any(n.get('hasMissingFont') is not False for n in selected):
            errors.append('Fonte ausente ou não verificada: ' + role)
        actual = ' '.join(n.get('characters', '') for n in selected)
        normalize = lambda value: ' '.join(value.split())
        if normalize(actual) != normalize(item['expected']):
            errors.append('Copy divergente: ' + role)
    if len(text_ids) != len(set(text_ids)):
        errors.append('Nós de texto reutilizados para blocos distintos.')

    elements = manifest.get('separateElements', [])
    ids = [item.get('id') for item in elements]
    if len(ids) != len(set(ids)):
        errors.append('Elementos independentes reutilizam o mesmo nó.')
    for item in elements:
        key, role = item.get('id'), item.get('role', 'elemento')
        node = nodes.get(key, {})
        if key == root.get('id') or not usable.get(key, False):
            errors.append('Elemento ausente, inacessível ou igual ao frame: ' + role)
        if item.get('allowedTypes') and node.get('type') not in item['allowedTypes']:
            errors.append('Tipo de nó incorreto: ' + role)
        if any(other in ancestors.get(key, ()) for other in ids if other != key):
            errors.append('Elementos exigidos como independentes estão aninhados: ' + role)
    if not manifest.get('texts') and not elements:
        errors.append('Manifesto sem critérios de conteúdo; auditoria inconclusiva.')
    if any(key in text_ids for key in ids):
        errors.append('Mesmo nó usado como texto e elemento visual independente.')
    return {
        'structuralPassed': not errors,
        'errors': errors,
        'nodeCount': len(nodes),
        'textCount': sum(n.get('type') == 'TEXT' for n in nodes.values()),
        'provenanceLabel': snapshot.get('source', 'unknown'),
        'provenanceAuthenticated': False,
        'visualReviewRequired': True,
        'liveEditTestRequired': True,
        'deliveryApproved': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    try:
        result = audit(json.loads(args.snapshot.read_text(encoding='utf-8-sig')), json.loads(args.manifest.read_text(encoding='utf-8-sig')))
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        result = {'structuralPassed': False, 'deliveryApproved': False, 'errors': ['Dados inválidos: ' + str(exc)]}
    output = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output + '\n', encoding='utf-8')
    print(output)
    return 0 if result['structuralPassed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
