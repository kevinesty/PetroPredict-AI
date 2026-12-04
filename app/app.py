from pathlib import Path
import sys
import json
import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0,str(ROOT))
st.set_page_config(page_title="PETROPREDICT AI",page_icon="◈",layout="wide")
st.html('''<style>
.hero{position:relative;overflow:hidden;padding:1.8rem 2rem;border:1px solid #2b425b;border-radius:24px;background:linear-gradient(120deg,#172438 0%,#132b3d 58%,#103d43 100%);margin:0 0 1.35rem;box-shadow:0 18px 42px rgba(2,8,23,.22)}
.hero:after{content:"";position:absolute;right:-7rem;top:-12rem;width:25rem;height:25rem;border:1px solid rgba(20,184,166,.18);border-radius:50%;box-shadow:0 0 0 30px rgba(20,184,166,.035),0 0 0 60px rgba(20,184,166,.025)}
.hero .eyebrow{position:relative;z-index:1;color:#5eead4;letter-spacing:.16em;font-size:.72rem;font-weight:700;text-transform:uppercase}
.hero h1{position:relative;z-index:1;margin:.35rem 0 .4rem;color:#f1f5f9;font-size:clamp(1.7rem,3vw,2.35rem);letter-spacing:-.035em}
.hero .muted{position:relative;z-index:1;color:#a8bacb;max-width:55rem;line-height:1.55}
.brand-mark{font-size:1.18rem;font-weight:750;letter-spacing:.025em;color:#f1f5f9}.brand-sub{color:#94a3b8;font-size:.82rem;line-height:1.45;margin:.35rem 0 .8rem}
.section-note{color:#94a3b8;font-size:.9rem;line-height:1.55;margin-top:-.45rem;margin-bottom:1rem}
.eyebrow-line{color:#5eead4;font-size:.72rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase}
.st-key-predict_submit button{background:#14B8A6!important;color:#062321!important;border:1px solid #5eead4!important;border-radius:12px!important;font-weight:750!important;box-shadow:0 8px 22px rgba(20,184,166,.18)!important;min-height:3rem}
.st-key-predict_submit button:hover{background:#2dd4bf!important;transform:translateY(-1px)}
.st-key-predict_submit button:focus-visible{outline:3px solid #fbbf24!important;outline-offset:3px}
.st-key-sample_filtered_csv button{border-radius:10px!important}
@media(max-width:768px){.hero{padding:1.25rem 1.2rem;border-radius:18px}.hero:after{right:-14rem}.section-note{font-size:.86rem}}
</style>''')
def read_json(path):
    try:return json.loads(path.read_text(encoding='utf-8'))
    except Exception:return None
audit=read_json(ROOT/'reports/results/audit.json'); results=read_json(ROOT/'reports/results/metrics.json')
sample=ROOT/'data/processed/sample.parquet'
st.sidebar.markdown('<div class="brand-mark">◈ PETROPREDICT <span style="color:#5eead4">AI</span></div><div class="brand-sub">Inteligencia operacional · 3W Petrobras</div>',unsafe_allow_html=True)
st.sidebar.badge('Dataset 3W · 2.0.0',icon=':material/database:',color='green')
st.sidebar.markdown('##### ÁREA DE TRABAJO')
nav_icons={'Dashboard':'◫','Exploración':'⌕','Eventos':'◈','Machine Learning':'▥','Predicción':'◉','Información':'ⓘ'}
page=st.sidebar.radio('NAVEGACIÓN',['Dashboard','Exploración','Eventos','Machine Learning','Predicción','Información'],format_func=lambda item:f'{nav_icons[item]}   {item}')
st.sidebar.markdown('')
st.sidebar.caption('SISTEMA LOCAL · MODELO ENTRENADO')
st.sidebar.caption('Prototipo académico · La salida requiere revisión técnica')
def hero(title,sub):st.markdown(f'<div class="hero"><div class="eyebrow">PETROPREDICT AI / 3W · ANALÍTICA OPERACIONAL</div><h1>{title}</h1><div class="muted">{sub}</div></div>',unsafe_allow_html=True)
def style_chart(fig):
    fig.update_layout(
        template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',
        font={'family':'Arial, sans-serif','color':'#CBD5E1','size':12},
        colorway=['#14B8A6','#38BDF8','#A78BFA','#F59E0B','#F87171','#34D399','#FB7185','#94A3B8'],
        margin={'l':16,'r':16,'t':52,'b':18},hoverlabel={'bgcolor':'#172438','bordercolor':'#334155','font_color':'#E2E8F0'},
        legend={'bgcolor':'rgba(0,0,0,0)','orientation':'h','yanchor':'bottom','y':1.02,'xanchor':'right','x':1},
    )
    fig.update_xaxes(gridcolor='rgba(148,163,184,.12)',linecolor='rgba(148,163,184,.18)',zerolinecolor='rgba(148,163,184,.2)')
    fig.update_yaxes(gridcolor='rgba(148,163,184,.12)',linecolor='rgba(148,163,184,.18)',zerolinecolor='rgba(148,163,184,.2)')
    return fig
variable_dictionary={
    'ABER-CKGL':('Apertura','Apertura del choke de gas lift (GLCK)','%'),
    'ABER-CKP':('Apertura','Apertura del choke de producción (PCK)','%'),
    'ESTADO-DHSV':('Estado operativo','Estado de la válvula de seguridad de fondo (DHSV)','0, 0.5 o 1'),
    'ESTADO-M1':('Estado operativo','Estado de la válvula maestra de producción (PMV)','0, 0.5 o 1'),
    'ESTADO-M2':('Estado operativo','Estado de la válvula maestra del anular (AMV)','0, 0.5 o 1'),
    'ESTADO-PXO':('Estado operativo','Estado de la válvula crossover (PXO)','0, 0.5 o 1'),
    'ESTADO-SDV-GL':('Estado operativo','Estado de la válvula de cierre de gas lift (SDV)','0, 0.5 o 1'),
    'ESTADO-SDV-P':('Estado operativo','Estado de la válvula de cierre de producción (SDV)','0, 0.5 o 1'),
    'ESTADO-W1':('Estado operativo','Estado de la válvula lateral de producción (PWV)','0, 0.5 o 1'),
    'ESTADO-W2':('Estado operativo','Estado de la válvula lateral del anular (AWV)','0, 0.5 o 1'),
    'ESTADO-XO':('Estado operativo','Estado de la válvula crossover (XO)','0, 0.5 o 1'),
    'P-ANULAR':('Presión','Presión en el anular del pozo','Pa'),
    'P-JUS-BS':('Presión','Presión aguas abajo de la bomba de servicio (SP)','Pa'),
    'P-JUS-CKGL':('Presión','Presión aguas abajo del choke de gas lift (GLCK)','Pa'),
    'P-JUS-CKP':('Presión','Presión aguas abajo del choke de producción (PCK)','Pa'),
    'P-MON-CKGL':('Presión','Presión aguas arriba del choke de gas lift (GLCK)','Pa'),
    'P-MON-CKP':('Presión','Presión aguas arriba del choke de producción (PCK)','Pa'),
    'P-MON-SDV-P':('Presión','Presión aguas arriba de la válvula de cierre de producción (SDV)','Pa'),
    'P-PDG':('Presión','Presión de fondo medida por el sensor permanente (PDG)','Pa'),
    'PT-P':('Presión','Presión submarina aguas abajo de la válvula lateral de producción (PWV)','Pa'),
    'P-TPT':('Presión','Presión submarina en el transductor TPT','Pa'),
    'QBS':('Caudal','Caudal en la bomba de servicio (SP)','m³/s'),
    'QGL':('Caudal','Caudal de gas lift','m³/s'),
    'T-JUS-CKP':('Temperatura','Temperatura aguas abajo del choke de producción (PCK)','°C'),
    'T-MON-CKP':('Temperatura','Temperatura aguas arriba del choke de producción (PCK)','°C'),
    'T-PDG':('Temperatura','Temperatura de fondo medida por el sensor permanente (PDG)','°C'),
    'T-TPT':('Temperatura','Temperatura submarina en el transductor TPT','°C'),
}
if page=='Dashboard':
    hero('Lectura operacional, con evidencia.','Clasificador supervisado de condiciones registradas en pozos petroleros. No estima fallas futuras.')
    if results:
        selected=next((row for row in results['metrics'] if row['model']==results['best_model']),None)
    else:selected=None
    with st.container(border=True):
        k1,k2,k3,k4=st.columns(4)
        k1.metric('Registros analizados',f'{audit.get("selected_rows",0):,}' if audit else 'Pendiente')
        k2.metric('Clases observadas',len(audit.get('selected_classes',{})) if audit else '—')
        k3.metric('Macro F1 · modelo elegido',f"{selected['f1_macro']:.3f}" if selected else '—')
        k4.metric('Modelo seleccionado',results.get('best_model','Pendiente') if results else 'Pendiente')
    st.subheader('Resumen del sistema')
    left,right=st.columns([1.05,1.25])
    with left,st.container(border=True):
        st.markdown('<div class="eyebrow-line">OBJETIVO DEL MODELO</div>',unsafe_allow_html=True)
        st.write('Clasificar el estado etiquetado de una observación del dataset 3W y apoyar la exploración de señales. La salida no constituye diagnóstico ni pronóstico de una falla futura.')
        st.caption('Fuente real · 3W Petrobras 2.0.0 · Separación de evaluación agrupada por pozo o instancia.')
    with right,st.container(border=True):
        st.markdown('<div class="eyebrow-line">COMPARATIVA · MACRO F1</div>',unsafe_allow_html=True)
        if results:
            score_df=pd.DataFrame(results['metrics']).sort_values('f1_macro',ascending=True)
            score_colors={row['model']:('#14B8A6' if row['model']==results['best_model'] else '#527086') for row in results['metrics']}
            fig=px.bar(score_df,x='f1_macro',y='model',orientation='h',color='model',color_discrete_map=score_colors,text='f1_macro',labels={'f1_macro':'Macro F1','model':'Modelo'})
            fig.update_traces(texttemplate='%{text:.3f}',textposition='outside',cliponaxis=False)
            fig.update_xaxes(range=[0,1],title=None);fig.update_yaxes(title=None)
            st.plotly_chart(style_chart(fig),width='stretch',config={'displayModeBar':False})
    if results:
        st.subheader('Rendimiento sobre grupos retenidos')
        st.caption('Métricas calculadas sobre la partición de prueba; valores experimentales sin recalcular.')
        st.dataframe(pd.DataFrame(results['metrics']).set_index('model'),width='stretch')
elif page=='Exploración':
    hero('Exploración de datos','Auditoría, balance, origen y comportamiento de variables.')
    if audit:
        st.write(f"Filas auditadas: **{audit['rows']:,}** · seleccionadas: **{audit.get('selected_rows',0):,}** · reducción: **{audit.get('reduction_pct',0):.2f}%**")
        c1,c2=st.columns(2)
        c1.plotly_chart(style_chart(px.bar(pd.DataFrame({'Clase':list(audit.get('selected_classes',{}).keys()),'Registros':list(audit.get('selected_classes',{}).values())}),x='Clase',y='Registros',title='Distribución de clases',labels={'Clase':'Clase','Registros':'Observaciones'})),width='stretch',config={'displayModeBar':False})
        src=audit.get('selected_sources',audit.get('sources',{}))
        c2.plotly_chart(style_chart(px.pie(names=list(src),values=list(src.values()),hole=.66,title='Procedencia de las observaciones',color_discrete_sequence=['#14B8A6','#38BDF8','#A78BFA'])),width='stretch',config={'displayModeBar':False})
        feature_audit=pd.DataFrame(audit['features']).T
        feature_audit=feature_audit.rename(columns={'nunique':'unique','nunique_sample':'unique_sample'})
        feature_audit['present']=feature_audit['present'].map({True:'Presente',False:'Ausente'})
        feature_audit['constant_sample']=feature_audit['constant_sample'].map({True:'Constante',False:'No constante'})
        feature_audit=feature_audit.rename_axis('Variable').reset_index()
        st.dataframe(feature_audit,hide_index=True,width='stretch')
        if sample.exists():
            sdf=pd.read_parquet(sample); feats=[f for f in ['P-ANULAR','P-PDG','P-TPT','P-MON-CKP','QGL','T-TPT','T-PDG'] if f in sdf]
            a,b=st.columns(2)
            a.plotly_chart(style_chart(px.bar(pd.DataFrame({'Variable':feats,'Faltantes %':[sdf[f].isna().mean()*100 for f in feats]}),x='Variable',y='Faltantes %',title='Disponibilidad de señales',labels={'Faltantes %':'Valores ausentes (%)'})),width='stretch',config={'displayModeBar':False})
            if len(feats)>1:
                corr=px.imshow(sdf[feats].corr(),text_auto='.2f',color_continuous_scale=[[0,'#172438'],[.5,'#126D70'],[1,'#5EEAD4']],title='Relación entre señales',aspect='auto')
                b.plotly_chart(style_chart(corr),width='stretch',config={'displayModeBar':False})
    else: st.warning('Incorpora el dataset para generar la auditoría. Sigue las instrucciones en data/raw/README.md.')
    if sample.exists():
        df=pd.read_parquet(sample)
        st.subheader('Vista de la muestra')
        st.markdown('<div class="section-note">Observaciones originales de 3W, ordenadas por cobertura de señales. Los datos ausentes se conservan como ausentes.</div>',unsafe_allow_html=True)
        feature_cols=[f for f in ['P-ANULAR','P-PDG','P-TPT','P-MON-CKP','QGL','T-TPT','T-PDG'] if f in df.columns]
        metadata_columns={'timestamp','class','state','_instance','_group','_source'}
        observation_variables=[c for c in df.columns if c not in metadata_columns]
        classes=sorted(df['class'].dropna().unique().tolist())
        sources=sorted(df['_source'].dropna().astype(str).unique().tolist()) if '_source' in df else []
        st.session_state.setdefault('sample_variable_filter','Todas las señales')
        st.session_state.setdefault('sample_class_filter',classes)
        st.session_state.setdefault('sample_source_filter',sources)
        def reset_sample_filters():
            st.session_state['sample_variable_filter']='Todas las señales'
            st.session_state['sample_class_filter']=classes
            st.session_state['sample_source_filter']=sources
        st.button('Restablecer filtros',key='sample_reset_filters',on_click=reset_sample_filters)
        f1,f2,f3=st.columns([1.25,1.2,1.2])
        selected_variable=f1.selectbox('Disponibilidad de variable',['Todas las señales',*feature_cols],key='sample_variable_filter')
        selected_classes=f2.multiselect('Clase',classes,key='sample_class_filter',format_func=lambda value:str(int(value)))
        selected_sources=f3.multiselect('Origen',sources,key='sample_source_filter')

        sample_rows=df.copy()
        sample_rows['_sample_row']=sample_rows.index
        sample_rows['_available_signals']=sample_rows[feature_cols].notna().sum(axis=1)
        if selected_classes:
            sample_rows=sample_rows[sample_rows['class'].isin(selected_classes)]
        else:
            sample_rows=sample_rows.iloc[0:0]
        if '_source' in sample_rows:
            sample_rows=sample_rows[sample_rows['_source'].isin(selected_sources)]
        if selected_variable=='Todas las señales':
            sample_rows=sample_rows[sample_rows['_available_signals']>0]
        else:
            sample_rows=sample_rows[sample_rows[selected_variable].notna()]
        filtered_count=len(sample_rows)
        sample_rows=sample_rows.sort_values(['_available_signals','timestamp'],ascending=[False,True],kind='mergesort')
        if filtered_count:
            preview=sample_rows.head(30).copy()
            preview=preview.rename(columns={'_sample_row':'Fila original','_available_signals':'Señales disponibles'})
            preview_cols=['Fila original','timestamp','class','state','_group','_source','_instance','Señales disponibles',*feature_cols]
            preview_cols=[c for c in preview_cols if c in preview.columns]
            table_key=f"sample_rows_{abs(hash((selected_variable,tuple(selected_classes),tuple(selected_sources))))}"
            selection=st.dataframe(preview[preview_cols],hide_index=True,on_select='rerun',selection_mode='single-row',key=table_key,width='stretch')
            st.caption(f'{filtered_count:,} registros cumplen los filtros; se muestran hasta 30 ordenados por cobertura de señales.')
            export_df=sample_rows.drop(columns=['_sample_row','_available_signals'])
            st.download_button('Descargar registros filtrados (CSV)',data=export_df.to_csv(index=False),file_name='petropredict_muestra_filtrada.csv',mime='text/csv',key='sample_filtered_csv')
            selected_rows=selection.selection.rows
            if selected_rows:
                record_id=int(preview.iloc[selected_rows[0]].name)
                record=df.iloc[record_id]
                st.markdown('#### Observación seleccionada')
                m1,m2,m3=st.columns(3)
                m1.write(f"**Timestamp:** {record.get('timestamp')}")
                m2.write(f"**Clase:** {record.get('class')}")
                m3.write(f"**State:** {record.get('state')}")
                m4,m5,m6=st.columns(3)
                m4.write(f"**_group:** {record.get('_group')}")
                m5.write(f"**_source:** {record.get('_source')}")
                m6.write(f"**Instancia:** {record.get('_instance')}")

                details=[]
                for variable in observation_variables:
                    category,description,unit=variable_dictionary.get(variable,('Sin clasificar','Descripción no disponible en el diccionario local oficial','—'))
                    value=record[variable]
                    available=not pd.isna(value)
                    details.append({'Variable':variable,'Tipo':category,'Descripción':description,'Unidad':unit,'Valor':value,'Disponibilidad':'Disponible' if available else 'Ausente'})
                st.dataframe(pd.DataFrame(details),hide_index=True)
        else:
            st.info('No hay observaciones que cumplan los filtros. Prueba otra variable, clase u origen.')

        with st.expander('Diccionario de variables 3W'):
            dictionary_rows=[]
            for variable in [*observation_variables,'class','state','timestamp']:
                if variable in ('class','state','timestamp'):
                    record_info={'class':('Etiqueta operacional','Etiqueta de la observación','—'),'state':('Estado operativo','Estado operacional del pozo','—'),'timestamp':('Tiempo','Instante en que se generó la observación','—')}[variable]
                    dictionary_rows.append({'Variable':variable,'Tipo':record_info[0],'Descripción':record_info[1],'Unidad':record_info[2]})
                elif variable in variable_dictionary:
                    category,description,unit=variable_dictionary[variable]
                    dictionary_rows.append({'Variable':variable,'Tipo':category,'Descripción':description,'Unidad':unit})
            st.dataframe(pd.DataFrame(dictionary_rows),hide_index=True,width='stretch')
            st.caption('Descripciones y unidades tomadas de la configuración oficial de 3W Dataset 2.0.0: [dataset.ini](https://github.com/petrobras/3W/blob/main/dataset/dataset.ini).')
elif page=='Eventos':
    hero('Análisis de eventos','Frecuencia y señales observadas por etiqueta.')
    if sample.exists():
        df=pd.read_parquet(sample); c1,c2=st.columns(2)
        counts=df['class'].value_counts().sort_index().rename_axis('Clase').reset_index(name='Registros')
        c1.plotly_chart(style_chart(px.bar(counts,x='Clase',y='Registros',title='Frecuencia por etiqueta',labels={'class':'Clase','Registros':'Observaciones'})),width='stretch',config={'displayModeBar':False})
        feat=[x for x in ['P-ANULAR','P-PDG','P-TPT','P-MON-CKP','QGL','T-TPT','T-PDG'] if x in df]
        if feat:
            chosen=st.selectbox('Variable operacional',feat)
            box=px.box(df,x='class',y=chosen,color='class',title=f'Distribución de {chosen} por etiqueta',labels={'class':'Etiqueta','y':chosen},points=False)
            c2.plotly_chart(style_chart(box),width='stretch',config={'displayModeBar':False})
        st.caption('Las etiquetas con offset 100 representan estados transitorios; se muestran como códigos distintos de la condición estable.')
    else: st.warning('Sin muestra cargada; no se generan gráficos ficticios.')
elif page=='Machine Learning':
    hero('Evaluación del modelo','Comparación sobre una partición agrupada para reducir fuga entre observaciones relacionadas.')
    if results:
        chosen=next((row for row in results['metrics'] if row['model']==results['best_model']),None)
        st.markdown('<div class="eyebrow-line">MODELO DESTACADO · SELECCIÓN POR MACRO F1</div>',unsafe_allow_html=True)
        with st.container(border=True):
            a,b,c,d=st.columns(4)
            a.metric('Modelo elegido',results['best_model'])
            b.metric('Macro F1',f"{chosen['f1_macro']:.3f}" if chosen else '—')
            c.metric('Accuracy',f"{chosen['accuracy']:.3f}" if chosen else '—')
            d.metric('Weighted F1',f"{chosen['f1_weighted']:.3f}" if chosen else '—')
        st.subheader('Comparación de modelos')
        st.dataframe(pd.DataFrame(results['metrics']).sort_values('f1_macro',ascending=False),width='stretch')
        st.write('Cobertura de clase en entrenamiento y prueba')
        with st.expander('Ver grupos y etiquetas incluidas',icon=':material/tune:'):
            st.json(results['class_coverage'])
        name=st.selectbox('Matriz de confusión',list(results['confusion_matrices']))
        cm=results['confusion_matrices'][name]
        matrix=px.imshow(cm['matrix'],x=cm['labels'],y=cm['labels'],text_auto=True,color_continuous_scale=[[0,'#172438'],[.45,'#126D70'],[1,'#5EEAD4']],labels={'x':'Clase predicha','y':'Clase real'},aspect='auto',title=f'Matriz de confusión · {name}')
        matrix.update_layout(height=640,font={'size':10})
        st.plotly_chart(style_chart(matrix),width='stretch',config={'displayModeBar':False})
        st.subheader('Desempeño por clase')
        report=results['reports'][name]
        class_rows=[{'Clase':label,'F1':vals['f1-score'],'Precisión':vals['precision'],'Recall':vals['recall'],'Soporte':int(vals['support'])} for label,vals in report.items() if label not in ('accuracy','macro avg','weighted avg')]
        class_metrics=pd.DataFrame(class_rows)
        class_chart=px.bar(class_metrics.sort_values('F1'),x='F1',y='Clase',orientation='h',color='F1',color_continuous_scale=[[0,'#F87171'],[.45,'#F59E0B'],[1,'#14B8A6']],hover_data=['Precisión','Recall','Soporte'],title='F1 por etiqueta')
        class_chart.update_xaxes(range=[0,1],title='F1');class_chart.update_yaxes(title=None)
        st.plotly_chart(style_chart(class_chart),width='stretch',config={'displayModeBar':False})
        st.dataframe(class_metrics.set_index('Clase'),width='stretch')
        st.caption('Las clases ausentes de la partición de prueba no se pueden evaluar. Consulte reports/results/metrics.json.')
    else: st.warning('Entrenamiento pendiente. No hay resultados medidos todavía.')
elif page=='Predicción':
    hero('Clasificación de una observación','Ingresa señales operacionales en las unidades originales indicadas por 3W.')
    model_file=ROOT/'models/petro_predict_pipeline.joblib'
    if not model_file.exists(): st.error('Predicción deshabilitada: no existe un pipeline entrenado con datos reales.')
    else:
        bundle=joblib.load(model_file); model=bundle['model']; features=bundle['features']
        with st.form('predict',enter_to_submit=False):
            vals={}
            profile=bundle.get('input_profile',{})
            input_groups=[('Presión','◌',['P-ANULAR','P-PDG','P-TPT','P-MON-CKP']),('Caudal','↗',['QGL']),('Temperatura','⌁',['T-TPT','T-PDG'])]
            ordered=[f for _,_,members in input_groups for f in members if f in features]
            ordered.extend(f for f in features if f not in ordered)
            for group,icon,members in input_groups:
                group_features=[f for f in ordered if f in members]
                if not group_features:continue
                with st.container(border=True):
                    st.markdown(f'<div class="eyebrow-line">{icon} &nbsp; {group}</div>',unsafe_allow_html=True)
                    cols=st.columns(2)
                    for i,f in enumerate(group_features):
                        p=profile.get(f,{}); kwargs={'value':p.get('median',0.0),'format':'%.6g','help':'Usa la unidad de medida documentada en dataset.ini.'}
                        if f in {'P-ANULAR','P-PDG','P-TPT','P-MON-CKP'}:
                            # Mantiene el paso visible para los canales de presión en Pa.
                            kwargs.update(step=1000.0,format='%.2f',key=f'prediction_{f}')
                        elif p.get('min') is not None and p.get('max') is not None and p['min']<p['max']:
                            kwargs.update(min_value=p['min'],max_value=p['max'])
                        vals[f]=cols[i%2].number_input(f,**kwargs)
            go=st.form_submit_button('Clasificar observación',type='primary',width='stretch',key='predict_submit')
        if go:
            x=pd.DataFrame([vals]); pred=int(model.predict(x)[0]); names=bundle['labels']; st.success(f"Clase estimada: {names.get(pred,str(pred))} (etiqueta {pred})")
            if hasattr(model,'predict_proba'):
                probs=model.predict_proba(x)[0]
                prob_df=pd.DataFrame({'Clase':[names.get(int(c),str(c)) for c in model.classes_],'Probabilidad':probs}).sort_values('Probabilidad',ascending=False)
                with st.container(border=True):
                    st.subheader('Probabilidades del modelo')
                    prob_chart=px.bar(prob_df.head(10).sort_values('Probabilidad'),x='Probabilidad',y='Clase',orientation='h',color='Probabilidad',color_continuous_scale=[[0,'#274255'],[1,'#14B8A6']],labels={'Probabilidad':'Probabilidad estimada'})
                    prob_chart.update_layout(height=360)
                    prob_chart.update_xaxes(tickformat='.0%',tickangle=0,range=[0,max(.01,float(prob_df['Probabilidad'].max())*1.12)],title=None);prob_chart.update_yaxes(title=None,tickfont={'size':10})
                    prob_chart.update_coloraxes(showscale=False)
                    st.plotly_chart(style_chart(prob_chart),width='stretch',config={'displayModeBar':False})
                    st.dataframe(prob_df,width='stretch',hide_index=True)
            st.subheader('Variables introducidas')
            st.dataframe(pd.DataFrame({'Variable':list(vals),'Valor ingresado':list(vals.values())}),width='stretch',hide_index=True)
            st.caption('Resultado del modelo para una observación ingresada; requiere interpretación y validación por especialistas.')
elif page=='Información':
    hero('Método y alcance','Un prototipo reproducible para explorar clasificación de eventos registrados.')
    info1,info2=st.columns(2)
    with info1,st.container(border=True):
        st.markdown('<div class="eyebrow-line">FUENTE DE DATOS</div>',unsafe_allow_html=True)
        st.write('3W Petrobras es una colección pública de series temporales multivariadas de pozos, con instancias reales, simuladas y dibujadas. Las etiquetas representan operación normal y nueve tipos de evento.')
        st.markdown('[Repositorio oficial Petrobras/3W](https://github.com/petrobras/3W) · Dataset CC BY 4.0.')
    with info2,st.container(border=True):
        st.markdown('<div class="eyebrow-line">USO PREVISTO</div>',unsafe_allow_html=True)
        st.write('El prototipo apoya la exploración de señales y la clasificación de observaciones registradas para ingenieros de producción, analistas, técnicos y supervisores.')
        st.caption('No es una herramienta validada para operación de campo.')
    st.subheader('Arquitectura de solución')
    st.code('Parquet 3W  →  Auditoría y muestra ≤20,000  →  Preparación  →  Split agrupado  →  Modelos  →  Evaluación  →  Streamlit',language='text')
    st.subheader('Metodología y límites')
    with st.container(border=True):
        st.write('La evaluación depende del subconjunto disponible y de la cobertura de grupos independientes. Se conservan las clases transitorias con etiquetas 101–109 como códigos separados; en esta muestra solo aparecen 101, 102 y 105–109. La app clasifica observaciones registradas, no estima fallas futuras y no reemplaza procedimientos ni juicio técnico.')
