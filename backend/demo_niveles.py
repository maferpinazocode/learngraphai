"""
Demostración del filtrado por nivel del estudiante
"""
from learning_path_generator import get_all_concepts_with_metadata, filter_by_level

# Obtener todos los conceptos
all_concepts = get_all_concepts_with_metadata()
print('📚 TODOS LOS CONCEPTOS EN LA BASE DE DATOS:')
print(f'Total: {len(all_concepts)} conceptos\n')

# Mostrar todos
for c in all_concepts:
    nivel = c.get('nivel', 'N/A')
    print(f'  • {c.get("nombre")}: [{nivel}]')

# Simular estudiante de nivel INTERMEDIO
concept_map = {c['concepto']: c for c in all_concepts}
all_iris = [c['concepto'] for c in all_concepts]

print('\n' + '='*60)
print('🎓 ESTUDIANTE NIVEL INTERMEDIO seleccionado')
print('Permitidos: basico + intermedio')
print('='*60 + '\n')

# Filtrar
filtered = filter_by_level(all_iris, concept_map, 'intermedio')

print(f'✅ CONCEPTOS EN LA RUTA: {len(filtered)}')
for iri in filtered:
    c = concept_map[iri]
    nivel = c.get('nivel', 'N/A')
    print(f'  ✓ {c.get("nombre")}: [{nivel}]')

print(f'\n❌ CONCEPTOS EXCLUIDOS: {len(all_concepts) - len(filtered)}')
for iri in all_iris:
    if iri not in filtered:
        c = concept_map[iri]
        nivel = c.get('nivel', 'N/A')
        print(f'  ✗ {c.get("nombre")}: [{nivel}] (muy avanzado para este nivel)')

print('\n' + '='*60)
print('🟢 NIVEL BÁSICO: Solo conceptos básicos')
print('🟠 NIVEL INTERMEDIO: Básicos + Intermedios')
print('🔴 NIVEL AVANZADO: Todos los conceptos')
print('='*60)
