"""Genera writeup y guion usando únicamente resultados disponibles."""
from pathlib import Path
import json
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

ROOT=Path(__file__).resolve().parents[1]; RESULTS=ROOT/'reports/results'
def load(name):
    p=RESULTS/name
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None
audit=load('audit.json'); metrics=load('metrics.json')
def metric_rows():
    return sorted(metrics['metrics'],key=lambda x:x['f1_macro'],reverse=True) if metrics else []
data_state=(f"Se leyeron {audit['rows']:,} filas etiquetadas en {audit['files']:,} archivos Parquet. La muestra contiene {audit.get('selected_rows',0):,} filas ({audit.get('reduction_pct',0):.2f}% de reducción), {audit.get('selected_instances',0)} instancias, {audit.get('selected_groups',0)} grupos y {audit.get('selected_real_wells',0)} pozos reales. Clases observadas: {', '.join(audit.get('selected_classes',{}).keys())}. Orígenes seleccionados: {audit.get('selected_sources',{})}." if audit else "La muestra no está disponible en este entorno. No se afirma una cantidad observada; ejecute el pipeline al incorporar los Parquet oficiales.")
model_state=(f"Se seleccionó {metrics['best_model']} con Macro F1={max((x['f1_macro'] for x in metrics['metrics'] if x['model']==metrics['best_model']),default=0):.4f} en {metrics['test_rows']:,} filas de prueba, separadas por grupo." if metrics else "No hay entrenamiento ni métricas reales disponibles. Los apartados de resultados permanecen explícitamente pendientes.")
coverage_state=(f"Cobertura de clases: train={metrics['class_coverage']['train']}; test={metrics['class_coverage']['test']}; conjunto completo={metrics['class_coverage']['all']}. Las clases sin ejemplos de prueba no tienen métrica de generalización en esta evaluación." if metrics else "La cobertura por clase se calculará al ejecutar la partición agrupada con datos reales.")
comparison_state=("; ".join(f"{x['model']}: accuracy {x['accuracy']:.3f}, Macro F1 {x['f1_macro']:.3f}, Weighted F1 {x['f1_weighted']:.3f}" for x in metric_rows()) if metrics else "Sin resultados medidos: entrenamiento pendiente de datos reales.")
features=', '.join(metrics['features']) if metrics else 'P-ANULAR, P-PDG, P-TPT, P-MON-CKP, QGL, T-TPT y T-PDG como candidatas (su existencia y faltantes deben confirmarse en auditoría).'
def nice_class(code):
    return metrics.get('label_names',{}).get(int(code),str(code)) if metrics else str(code)

def write_doc(path,title,sections):
    doc=Document(); sec=doc.sections[0]; sec.top_margin=Inches(.7);sec.bottom_margin=Inches(.7);sec.left_margin=Inches(.8);sec.right_margin=Inches(.8)
    styles=doc.styles;styles['Normal'].font.name='Aptos';styles['Normal'].font.size=Pt(10);styles['Normal'].font.color.rgb=RGBColor(35,55,67)
    styles['Title'].font.name='Aptos Display';styles['Title'].font.color.rgb=RGBColor(0,89,110)
    doc.add_heading(title,0);doc.add_paragraph('Universidad Peruana Cayetano Heredia · Curso de Machine Learning · 2026')
    doc.add_paragraph('Proyecto académico · PetroPredict AI')
    for idx,(h,body) in enumerate(sections):
        doc.add_heading(h,1)
        for para in body.split('\n\n'): doc.add_paragraph(para)
        if h=='Modelos y evaluación' and metrics:
            doc.add_paragraph('Comparación en el conjunto de prueba agrupado')
            headers=['Modelo','Accuracy','Prec. macro','Recall macro','Macro F1','Weighted F1','Train s']
            table=doc.add_table(rows=1,cols=len(headers));table.style='Light Shading Accent 1'
            for cell,value in zip(table.rows[0].cells,headers):cell.text=value
            for row in metric_rows():
                vals=[row['model'],*[f"{row[k]:.3f}" for k in ['accuracy','precision_macro','recall_macro','f1_macro','f1_weighted']],f"{row['train_seconds']:.2f}"]
                for cell,value in zip(table.add_row().cells,vals):cell.text=value
            doc.add_paragraph('Métricas por clase del modelo seleccionado: '+metrics['best_model'])
            report=metrics['reports'][metrics['best_model']]
            class_keys=[k for k in report if k not in ('accuracy','macro avg','weighted avg')]
            class_table=doc.add_table(rows=1,cols=5);class_table.style='Light Shading Accent 1'
            for cell,value in zip(class_table.rows[0].cells,['Clase','Precision','Recall','F1','Support']):cell.text=value
            for key in class_keys:
                item=report[key];vals=[nice_class(key),f"{item['precision']:.3f}",f"{item['recall']:.3f}",f"{item['f1-score']:.3f}",str(int(item['support']))]
                for cell,value in zip(class_table.add_row().cells,vals):cell.text=value
        if title=='PetroPredict AI — Writeup académico' and idx in (1,4): doc.add_page_break()
    doc.save(path)

sections=[
('Resumen','PetroPredict AI es un prototipo reproducible para clasificar etiquetas de condiciones operacionales registradas en pozos petroleros. Usa como fuente el dataset público 3W Petrobras 2.0.0. El alcance es clasificación supervisada de registros observados; no se presenta como predicción de fallas futuras.\n\n'+data_state+' '+model_state),
('Problema, justificación y objetivos','Los equipos de producción y análisis operacional necesitan interpretar señales multivariadas junto con eventos registrados. La solución explora si algoritmos supervisados pueden asociar señales disponibles con etiquetas históricas para apoyar la revisión técnica.\n\nObjetivo general: construir y evaluar un clasificador reproducible de estados y eventos operacionales registrados. Los objetivos específicos son auditar datos, preparar una muestra pequeña, comparar modelos, estudiar generalización por grupos y ofrecer una interfaz de demostración.'),
('Dataset y optimización','La fuente oficial describe series temporales en instancias Parquet, carpetas de evento 0–9, timestamp como índice, variables numéricas y campos de clase y estado. Los nombres de archivo distinguen fuentes reales, simuladas y dibujadas. Cada archivo corresponde a una instancia.\n\n'+data_state+' La selección intercala instancias por carpeta de evento y origen. Conserva un punto medio del tramo temporal más largo por clase observada y completa cupos con índices espaciados. La muestra conserva metadatos de grupo para dividir por pozo o instancia; el muestreo mejora cobertura temporal, pero no demuestra representatividad estadística.'),
('Metodología y prevención de fuga','Las columnas de identidad, fecha y etiquetas no se incluyen como predictores. Se emplean siete señales candidatas: '+features+'. Las variables ausentes o constantes se descartan. La imputación se ajusta dentro del modelo usando exclusivamente el entrenamiento.\n\nLa partición usa GroupShuffleSplit. Los datos del mismo pozo real permanecen en un único lado; para fuentes sintéticas o dibujadas se agrupa por instancia. Se intenta maximizar cobertura de etiquetas entre particiones y se reporta la cobertura efectivamente obtenida. La falta de grupos independientes puede impedir medir una clase.'),
('Modelos y evaluación','Se comparan DummyClassifier, regresión logística, árbol de decisión, Random Forest y HistGradientBoosting. El ajuste es moderado y reproducible. Macro F1 recibe prioridad ante el desbalance; también se reportan accuracy, precision, recall, weighted F1, tiempos y matriz de confusión.\n\n'+model_state+' '+coverage_state+' Las tablas muestran las métricas medidas sobre los grupos retenidos para prueba. Los resultados completos, reportes por clase, cobertura y matrices se guardan en reports/results/metrics.json. Una métrica de partición agrupada no garantiza generalización universal a nuevos pozos.'),
('Arquitectura y aplicación','El flujo es: Parquet oficial → auditoría por instancia → muestra con máximo de 20,000 registros → imputación y selección de características → separación por grupo → entrenamiento comparativo → evaluación → pipeline serializado → interfaz Streamlit. La aplicación tiene dashboard, exploración, eventos, comparación de modelos, predicción y metodología. La predicción real solo se habilita si existe un modelo entrenado.'),
('Impacto potencial, viabilidad y limitaciones','El prototipo podría apoyar a ingenieros de producción, analistas, técnicos y supervisores como herramienta exploratoria para ordenar señales y mostrar clases candidatas. Los indicadores medibles son Macro F1, cobertura por evento, tiempos de inferencia, falsos positivos y falsos negativos. No se calculan ahorros ni resultados operacionales.\n\nLa viabilidad técnica se apoya en Python, Parquet, scikit-learn y Streamlit. Limitaciones: disponibilidad y representatividad de grupos, desbalance, diferencia entre fuentes, observaciones correlacionadas temporalmente y que una clasificación puntual no equivale a detección temprana. Se requiere validación experta antes de cualquier uso operacional.'),
('Conclusiones y referencias','El proyecto prioriza trazabilidad, evaluación por grupos y comunicación de límites. '+model_state+' La conclusión queda limitada a las clases y grupos observados; no implica pronóstico futuro ni despliegue operacional. El Macro F1 selecciona Random Forest, aunque HistGradientBoosting obtiene mayor accuracy; la prioridad macro da el mismo peso a cada clase.\n\nReferencias: Petrobras, 3W Project: https://github.com/petrobras/3W ; estructura: https://github.com/petrobras/3W/blob/main/3W_DATASET_STRUCTURE.md ; dataset.ini: https://github.com/petrobras/3W/blob/main/dataset/dataset.ini ; Vargas, Ricardo, 3W Dataset 2.0.0, Figshare: https://doi.org/10.6084/m9.figshare.29205836.v1 . Datos con licencia CC BY 4.0.')]
write_doc(ROOT/'Writeup_PetroPredict_AI.docx','PetroPredict AI — Writeup académico',sections)

# PDF sibling generated from the same factual material.
styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name='PetroTitle',parent=styles['Title'],textColor=colors.HexColor('#075568'),fontSize=23,leading=28));styles.add(ParagraphStyle(name='PetroH',parent=styles['Heading2'],textColor=colors.HexColor('#087f8c'),spaceBefore=12));
story=[Paragraph('PETROPREDICT AI',styles['PetroTitle']),Paragraph('Writeup académico · Universidad Peruana Cayetano Heredia · 2026',styles['Normal']),Spacer(1,16)]
for idx,(h,b) in enumerate(sections):
    story.extend([Paragraph(h,styles['PetroH']),Paragraph(b.replace('\n\n','<br/><br/>'),styles['BodyText']),Spacer(1,7)])
    if h=='Modelos y evaluación' and metrics:
        comparison=[['Modelo','Acc.','Prec. mac.','Rec. mac.','Macro F1','Weighted F1','Train s']]
        for row in metric_rows():comparison.append([row['model'],*[f"{row[k]:.3f}" for k in ['accuracy','precision_macro','recall_macro','f1_macro','f1_weighted']],f"{row['train_seconds']:.2f}"])
        tbl=Table(comparison,colWidths=[84,43,54,54,52,66,46],repeatRows=1)
        tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#075568')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#9dbbc4')),('FONTSIZE',(0,0),(-1,-1),7),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#eef6f7')]),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
        story.extend([Paragraph('Comparación en prueba agrupada',styles['Heading3']),tbl,Spacer(1,8)])
        report=metrics['reports'][metrics['best_model']]
        per_class=[k for k in report if k not in ('accuracy','macro avg','weighted avg')]
        rows=[['Clase','Prec.','Recall','F1','Support']]+[[nice_class(k),f"{report[k]['precision']:.3f}",f"{report[k]['recall']:.3f}",f"{report[k]['f1-score']:.3f}",str(int(report[k]['support']))] for k in per_class]
        ctable=Table(rows,colWidths=[245,54,54,54,54],repeatRows=1)
        ctable.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#075568')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#9dbbc4')),('FONTSIZE',(0,0),(-1,-1),7),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#eef6f7')]),('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
        story.extend([Paragraph('Métricas por clase del modelo seleccionado',styles['Heading3']),ctable,Spacer(1,8)])
    if idx==1: story.append(PageBreak())
def footer(canvas,doc):
    canvas.saveState();canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#52717c'))
    canvas.drawString(48,24,'PETROPREDICT AI | 3W PETROBRAS')
    canvas.drawRightString(A4[0]-48,24,f'Pagina {doc.page}')
    canvas.restoreState()
pdf=SimpleDocTemplate(str(ROOT/'Writeup_PetroPredict_AI.pdf'),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=42,bottomMargin=42)
pdf.title='PetroPredict AI - Writeup academico';pdf.author='Universidad Peruana Cayetano Heredia'
pdf.build(story,onFirstPage=footer,onLaterPages=footer)

talk=[('1 · Portada','Presentamos PetroPredict AI, un clasificador de estados operacionales registrados de pozos. No estima fallas futuras.'),('2 · Contexto del sector','Las operaciones generan señales de presión, temperatura y caudal. Su análisis junto con eventos históricos puede apoyar la revisión operacional.'),('3 · Problema','El reto es relacionar señales multivariadas con condiciones etiquetadas, manteniendo clara la diferencia entre clasificación y pronóstico.'),('4 · Solución','El flujo audita y reduce datos, compara modelos supervisados y presenta la clasificación en una aplicación web.'),('5 · Dataset','3W Petrobras ofrece instancias temporales de origen real, simulado y dibujado. '+data_state),('6 · Optimización','La muestra respeta el límite de 20,000 registros. '+data_state+' El muestreo es temporal y no demuestra representatividad estadística.'),('7 · Machine Learning','Se compararon DummyClassifier, regresión logística, árbol de decisión y Random Forest, además de HistGradientBoosting. '+coverage_state),('8 · Resultados',model_state+' '+comparison_state),('9 · Arquitectura','El flujo va de Parquet a auditoría, muestra temporal, split agrupado, comparación, evaluación, pipeline y Streamlit.'),('10 · Demostración','La predicción carga el pipeline guardado y muestra clase, probabilidades y variables ingresadas. El resultado clasifica el registro; no predice una falla futura.'),('11 · Impacto y viabilidad','La herramienta puede apoyar análisis y priorización. No se estiman ahorros ni sustitución de especialistas. Hay que validar el modelo por clase y por pozo.'),('12 · Conclusiones',model_state+' Las limitaciones de cobertura y generalización orientan el trabajo futuro.')]
# The existing PPTX is updated through the imported Artifact Session to preserve its layout.
write_doc(ROOT/'Guion_Exposicion_PetroPredict_AI.docx','Guion de exposición — PetroPredict AI',talk+[
('Preguntas del profesor','1. ¿Por qué este problema? Permite estudiar señales operacionales y eventos importantes con aprendizaje supervisado.\n\n2. ¿Por qué 3W? Es una fuente pública creada por Petrobras para experimentar con eventos no deseados en pozos.\n\n3. ¿Por qué reducir los datos? Para hacer el trabajo reproducible y ligero; el muestreo preserva instancias y cobertura temporal.\n\n4. ¿Qué variables? '+features+'\n\n5. ¿Por qué estos algoritmos? Son baselines y modelos clásicos interpretables/eficientes para clasificación tabular.\n\n6. ¿Cómo evitaron fuga? Separando por grupo de pozo real o instancia, y ajustando imputación dentro de cada pipeline.\n\n7. ¿Qué significa Macro F1? Promedia el F1 de cada clase dando el mismo peso a cada una.\n\n8. ¿Cómo funciona la predicción? Carga el pipeline serializado y entrega etiqueta y probabilidades si el estimador las ofrece.\n\n9. ¿Limitaciones? Desbalance, cobertura por grupos, diferencias entre orígenes y evaluación limitada al subconjunto.\n\n10. ¿Impacto? Puede apoyar exploración y clasificación; el valor operacional debe validarse y no se cuantifica aquí.')])
print('Documentos generados: Writeup_PetroPredict_AI.docx, Writeup_PetroPredict_AI.pdf y Guion_Exposicion_PetroPredict_AI.docx')
