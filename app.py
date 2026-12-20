import streamlit as st
import pandas as pd
import requests, io, sqlite3
import plotly.express as px
import pymannkendall as mk
from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title='AgriWater AI',page_icon='🌱',layout='wide')
import base64
assets=Path(__file__).parent/'assets'
photo=assets/'farmland.jpg'
hero=base64.b64encode((photo if photo.exists() else assets/'landscape.svg').read_bytes()).decode()
mime='jpeg' if photo.exists() else 'svg+xml'
st.markdown(f"""<style>
.stApp {{background:#f3f7f3;color:#173c30}}
[data-testid="stSidebar"], [data-testid="collapsedControl"] {{display:none}}
[data-testid="stHeader"] {{background:transparent;pointer-events:none;height:2rem}}
[data-testid="stHeader"] button {{pointer-events:auto}}
.block-container {{max-width:1440px;padding:2.4rem 2rem 3rem}}
[data-testid="stVerticalBlock"] {{gap:.65rem}}
h1,h2,h3 {{color:#174b37!important;letter-spacing:-.025em}}
.brand {{font-size:26px;font-weight:800;color:#174b37;letter-spacing:-1px}}
.brand small {{font-size:11px;letter-spacing:1.4px;color:#527465}}
.hero {{background:linear-gradient(90deg,#092f25f5,#092f2540),url(data:image/{mime};base64,{hero}) center 55%/cover;padding:20px 28px;border-radius:18px;color:white;margin:2px 0 4px}}
.hero h1 {{color:white!important;font-size:clamp(25px,3vw,36px);margin:0;padding:0;line-height:1.15}}
.hero p {{color:#e7f5e6;font-size:14px;margin:5px 0}}
.eyebrow {{font-size:10px;letter-spacing:2px;font-weight:700;color:#c5e8d0}}
.stButton button {{border-radius:10px;min-height:38px;font-weight:600;transition:transform .15s,box-shadow .15s}}
.stButton button:hover {{transform:translateY(-2px);box-shadow:0 5px 14px #153c2420}}
[data-testid="stMetric"] {{background:white;border:1px solid #dce8df;padding:12px;border-radius:14px;box-shadow:0 4px 14px #153c2410}}
.kpi {{background:white;border:1px solid #dce8df;border-radius:16px;padding:15px;min-height:146px;box-shadow:0 4px 16px #153c2410;transition:transform .2s; border-top:3px solid var(--accent)}}
.kpi:hover {{transform:translateY(-3px)}} .kpi-icon {{font-size:22px}} .kpi-label {{font-size:13px;color:#52685e;font-weight:600}} .kpi-value {{font-size:clamp(22px,2.2vw,32px);font-weight:800;color:#163d30;line-height:1.3;white-space:nowrap}} .kpi-unit {{font-size:12px;font-weight:500;color:#52685e}} .kpi-meta {{font-size:11px;color:#52685e;margin-top:6px}} .kpi-trend {{font-size:12px;font-weight:700;color:#176447}}
[data-testid="stVerticalBlockBorderWrapper"], [data-testid="stChatMessage"] {{background:white;border-radius:16px}}
@media(max-width:700px) {{.block-container {{padding:2.5rem .9rem}} .hero {{padding:16px}} .kpi {{min-height:120px}}}}
</style><div class="brand">🌿 AgriWater AI <small> / SHAKARGARH · PAKISTAN</small></div>""",unsafe_allow_html=True)
nav=st.columns(4)
for c,name,label in zip(nav,['Farmer','Researcher','Kisan Assistant','Reports & Feedback'],['🌱 Overview','📊 Analytics','💬 Kisan AI','📄 Reports']):
    if c.button(label,use_container_width=True,type='primary' if st.session_state.get('page','Farmer')==name else 'secondary'): st.session_state['page']=name; st.rerun()
mode=st.session_state.get('page','Farmer')
left,right=st.columns([1,2])
lang=left.radio('Language / زبان',['English','اردو'],horizontal=True)
season=right.radio('Season / موسم',['Kharif','Rabi','Full year'],horizontal=True)
if mode=='Farmer':
    st.markdown("<div class='hero'><div class='eyebrow'>NASA POWER · HISTORICAL CLIMATE INTELLIGENCE</div><h1>Better water decisions.</h1><p>Understand your land. Explore the evidence. · Not a live forecast</p></div>",unsafe_allow_html=True)
ur=lang=='اردو'
months={'Kharif':[6,7,8,9],'Rabi':[11,12,1,2,3,4],'Full year':list(range(1,13))}[season]
@st.cache_data(ttl=86400)
def fetch():
    url='https://power.larc.nasa.gov/api/temporal/monthly/point'
    r=requests.get(url,params={'parameters':'PRECTOTCORR,T2M,GWETROOT,GWETTOP','community':'AG','longitude':75.16,'latitude':32.26,'start':1984,'end':2025,'format':'JSON'},timeout=90)
    r.raise_for_status(); p=r.json()['properties']['parameter']; rows=[]
    for k,v in p['PRECTOTCORR'].items():
        if len(k)==6 and 1<=int(k[4:])<=12:
            rows.append({'date':pd.to_datetime(k,format='%Y%m'),'rainfall_mm_day':v,'temperature_c':p['T2M'].get(k),'root_wetness':p['GWETROOT'].get(k),'surface_wetness':p['GWETTOP'].get(k)})
    return pd.DataFrame(rows).replace(-999,float('nan'))

settings_slot=st.empty()
settings=settings_slot.expander('Data centre • Fetch, upload or export historical data',expanded=False)
settings.caption('NASA POWER point: approximate Shakargarh location (32.26 N, 75.16 E). Verify coordinates before field use.')
upload=settings.file_uploader('Optional original monthly CSV',type='csv')
backup=Path(__file__).parent/'nasa_power_v3_backup.csv'
df=None; source='PRD summary only (unverified)'
if upload:
    try:
        df=pd.read_csv(upload); df['date']=pd.to_datetime(df['date']); df=df.drop_duplicates(subset=['date']); source='User-uploaded CSV; provenance not independently verified'
    except Exception as e: st.error(str(e)); df=None
elif settings.button('Fetch NASA POWER historical data'):
    try:
        st.session_state['power']=fetch()
        st.session_state['power'].to_csv(backup,index=False)
    except Exception as e: st.error(f'Data request failed: {e}')
if df is None and 'power' in st.session_state:
    df=st.session_state['power']; source='NASA POWER monthly point data (rainfall, temperature and soil wetness)'
if df is None and backup.exists():
    df=pd.read_csv(backup,parse_dates=['date']); source='NASA POWER cached monthly point data'
if df is not None:
    if 'root_wetness' not in df.columns: settings.warning('Older data: fetch again for soil wetness.')
    settings.download_button('Download monthly data CSV',df.to_csv(index=False),'monthly_data.csv','text/csv')
summary={'Kharif':('Increasing soil moisture reported','زمین کی نمی میں اضافہ رپورٹ ہوا ہے','Inspect standing water and drainage.','کھیت میں کھڑے پانی اور نکاسی آب کا جائزہ لیں۔'),'Rabi':('No clear soil moisture gain reported','زمین کی نمی میں واضح اضافہ رپورٹ نہیں ہوا','Check actual soil moisture before irrigation decisions.','آبپاشی کے فیصلے سے پہلے زمین کی نمی دیکھیں۔'),'Full year':('Increasing soil moisture reported','زمین کی نمی میں اضافہ رپورٹ ہوا ہے','Observe soil moisture and drainage.','زمین کی نمی اور نکاسی آب کا جائزہ لیں۔')}[season]
results=[]; series={}
if df is not None:
    d=df.copy(); d['month']=d.date.dt.month; d['year']=d.date.dt.year
    if season=='Rabi': d.loc[d.month>=11,'year']+=1
    d=d[d.month.isin(months)]
    for col in ['rainfall_mm_day','temperature_c','root_wetness','surface_wetness','soil_moisture','evapotranspiration','ndvi']:
        if col not in d: continue
        d[col]=pd.to_numeric(d[col],errors='coerce'); g=d.dropna(subset=[col]).groupby('year').agg(value=(col,'mean'),n=('month','nunique')); g=g[g.n==len(months)]
        if len(g)<8: continue
        series[col]=g.reset_index(); t=mk.original_test(g.value.to_numpy()); results.append({'variable':col,'trend':t.trend,'p':float(t.p),'sen_slope':float(t.slope),'years':len(g)})
        
    if not results: st.warning('Not enough complete seasons for trend analysis.')
labels={'rainfall_mm_day':('Rainfall','بارش','mm/day'),'temperature_c':('Temperature','درجہ حرارت','°C'),'root_wetness':('Root-zone wetness','جڑوں کی نمی','index'),'surface_wetness':('Surface wetness','سطح کی نمی','index'),'soil_moisture':('Soil moisture','زمین کی نمی',''),'ndvi':('Vegetation','سبزہ',''),'evapotranspiration':('Evapotranspiration','تبخیر','')}
def trend_text(r):
    return ({'increasing':'اضافہ','decreasing':'کمی','no trend':'واضح رجحان نہیں'}.get(r['trend'],r['trend']) if ur else {'increasing':'Increasing','decreasing':'Decreasing','no trend':'No clear trend'}.get(r['trend'],r['trend']))
if mode=='Farmer':
    st.subheader(('موسمی جائزہ' if ur else 'Your seasonal overview')+' · '+season)
    primary=['rainfall_mm_day','temperature_c','root_wetness','surface_wetness']; cards=st.columns(4)
    for card,key,icon,accent in zip(cards,primary,['🌧️','🌡️','🌱','💧'],['#3284b8','#c58b30','#23845b','#399b9d']):
        r=next((r for r in results if r['variable']==key),None)
        name=labels[key][int(ur)]
        value='—'; meta='Data unavailable'; trend='Fetch historical data'; unit=labels[key][2]
        if r:
            g=series[key]; value=f"{g.value.iloc[-1]:.2f}"; meta=f"{g.year.iloc[-1]} · {r['years']} seasons"; trend={'increasing':'↑','decreasing':'↓','no trend':'→'}.get(r['trend'],'')+' '+trend_text(r)
        card.markdown(f'<div class="kpi" style="--accent:{accent}"><div class="kpi-icon">{icon}</div><div class="kpi-label">{name}</div><div class="kpi-value">{value} <span class="kpi-unit">{unit}</span></div><div class="kpi-trend">{trend}</div><div class="kpi-meta">{meta}</div></div>',unsafe_allow_html=True)
    st.caption('Historical regional values · Wetness is a dimensionless index · '+source)
    if st.button('💬 Ask Kisan AI',key='quick_kisan'):
        st.session_state['page']='Kisan Assistant'; st.rerun()
    st.markdown('### '+('کھیت میں کیا دیکھیں؟' if ur else 'What to check in your field'))
    with st.container(border=True):
        st.markdown('**🌾 Field observation checklist**')
        st.checkbox('Check standing water / کھڑا پانی',key='field_water')
        st.checkbox('Inspect drainage / نکاسی آب',key='field_drain')
        st.checkbox('Observe actual soil moisture / زمین کی نمی',key='field_soil')
        st.info(summary[3 if ur else 2])
    st.caption('Draft observation guidance; expert review pending. Not an irrigation prescription.')
    with st.expander('Why am I seeing this? / شواہد'):
        st.write(source); st.write('Original FLDAS/MODIS findings remain unverified. POWER wetness is a separate dimensionless index, not volumetric soil moisture.')
        for r in results: st.write(labels[r['variable']][int(ur)],trend_text(r),'p =',round(r['p'],5))
    if 'rainfall_mm_day' in series:
        g=series['rainfall_mm_day']; base=g[g.year.between(1991,2020)]
        if len(base)==30: st.metric('Rainfall vs 1991–2020 normal',f"{g.value.iloc[-1]:.2f} mm/day",f"{g.value.iloc[-1]-base.value.mean():+.2f} mm/day",delta_color='off')
        with st.expander('Explore rainfall history'):
            st.plotly_chart(px.line(g,x='year',y='value',markers=True),use_container_width=True)
if mode=='Researcher':
    st.subheader('Climate explorer')
    if series:
        key=st.selectbox('Choose a variable',list(series),format_func=lambda k:labels[k][0]); g=series[key]
        fig=px.line(g,x='year',y='value',markers=True,labels={'value':labels[key][0]+' ('+labels[key][2]+')'})
        fig.update_traces(line_color='#16876d'); fig.update_layout(template='plotly_white',height=380,margin=dict(l=15,r=15,t=20,b=15)); st.plotly_chart(fig,use_container_width=True)
        st.dataframe(results,use_container_width=True); st.caption('Original Mann–Kendall; autocorrelation and multiple testing not adjusted. Slope per annual observation.')
    st.caption(source)
    if df is not None and 'rainfall_mm_day' in df:
        with st.expander('Compare Kharif and Rabi rainfall'):
            compare=[]
            for label,mm in [('Kharif',[6,7,8,9]),('Rabi',[11,12,1,2,3,4])]:
                z=df.copy(); z['month']=z.date.dt.month; z['year']=z.date.dt.year
                if label=='Rabi': z.loc[z.month>=11,'year']+=1
                z=z[z.month.isin(mm)].dropna(subset=['rainfall_mm_day']); g=z.groupby('year').agg(value=('rainfall_mm_day','mean'),n=('month','nunique')); g=g[g.n==len(mm)].reset_index(); g['season']=label; compare.append(g)
            st.plotly_chart(px.line(pd.concat(compare),x='year',y='value',color='season',labels={'value':'Rainfall (mm/day)'},color_discrete_sequence=['#16876d','#d19b38']),use_container_width=True)
if mode=='Kisan Assistant':
    from assistant import answer, generate
    st.subheader('Kisan AI Assistant / کسان معاون')
    language=st.radio('Answer language',['English','Urdu','Roman Urdu'],index=int(ur),horizontal=True)
    use_llm=st.checkbox('Optional local AI explanation (English only)',disabled=language!='English')
    st.caption('Historical evidence. Optional AI selects from controlled explanations; no generated numerical claims are displayed.')
    if st.button('Clear conversation'): st.session_state['chat_v4']=[]
    history=st.session_state.setdefault('chat_v4',[])
    for item in history:
        with st.chat_message(item['role']): st.markdown(item['text'])
    cols=st.columns(4); selected=None
    for c,q in zip(cols,['Rainfall trend','Temperature trend','Soil wetness','Field checks']):
        if c.button(q): selected=q
    q=st.chat_input('Ask Kisan / سوال پوچھیں') or selected
    if q:
        with st.chat_message('user'): st.write(q)
        history.append({'role':'user','text':q})
        text,rows=answer(q,language,season,results,series,source)
        if rows:
            text+='\n\n**Evidence:** '+source+' · '+season+'\n\n'+'; '.join(f"{r['variable']}: p={r['p']:.4g}, slope={r['sen_slope']:.4g}, n={r['years']}" for r in rows)
            text+='\n\nExploratory Mann–Kendall; no autocorrelation or multiple-testing adjustment.'
        with st.chat_message('assistant'):
            st.markdown(text)
            if use_llm and language=='English' and rows:
                try:
                    with st.spinner('Generating optional explanation...'): extra=generate(q,text)
                    st.caption('AI-selected explanation • controlled wording')
                    st.write(extra)
                    text+='\n\n**AI-selected explanation:** '+extra
                except Exception: st.info('Local model unavailable; evidence-based answer shown above.')
        history.append({'role':'assistant','text':text})
if mode=='Researcher': st.markdown('**Method:** monthly values averaged by complete season; Rabi assigned to harvest year. Original Mann–Kendall and Sen slope. POWER rainfall/temperature do not validate FLDAS moisture or MODIS NDVI findings.')
if ur: st.caption('اردو رہنمائی ابتدائی ہے۔ ماہر زراعت سے تصدیق ضروری ہے۔')
if mode=='Reports & Feedback':
    styles=getSampleStyleSheet(); buf=io.BytesIO(); story=[Paragraph('AgriWater AI - Seasonal briefing',styles['Title']),Paragraph(season,styles['Heading2']),Spacer(1,12),Paragraph(summary[2],styles['BodyText']),Paragraph('Regional evidence, not a field forecast. Expert review pending.',styles['BodyText']),Paragraph(source,styles['BodyText'])]
    for r in results: story.append(Paragraph(f"{r['variable']}: {r['trend']}; p={r['p']:.4f}; slope={r['sen_slope']:.4g}",styles['BodyText']))
    SimpleDocTemplate(buf).build(story); st.download_button('Download English briefing PDF',buf.getvalue(),'seasonal_briefing.pdf','application/pdf')
    st.subheader('Punjabi voice guidance'); audio=Path(__file__).parent/'audio'/f'{season.lower().replace(" ","_")}.mp3'
    if audio.exists(): st.audio(str(audio))
    else: st.info('Punjabi audio recording not bundled. Record the script in README and save it in the audio folder.')
    with st.form('feedback'):
        answer=st.radio('Does this match your observations?',['Yes','No','Not sure']); consent=st.checkbox('I agree to save this anonymous response / میں گمنام جواب محفوظ کرنے پر رضامند ہوں'); submit=st.form_submit_button('Submit feedback')
        if submit and consent:
            with sqlite3.connect('feedback.db') as db:
                db.execute('CREATE TABLE IF NOT EXISTS feedback (season TEXT, answer TEXT)'); db.execute('INSERT INTO feedback VALUES (?,?)',(season,answer))
            st.success('Saved locally. Cloud storage may reset.')
        elif submit: st.warning('Consent required.')


st.caption("AgriWater AI 5.1 · Shakargarh research prototype · Historical evidence, not a live forecast")
