fbx_data = base64.b64encode(fbx_path.read_bytes()).decode("ascii") if fbx_path.is_file() else ""
HTML = HTML.replace("__WOODMAN_FBX_BASE64__", fbx_data)
HTML = HTML.replace("__NORMAL_IMAGE__", "data:image/webp;base64," + ANOKO_NORMAL)
HTML = HTML.replace("__CAUGHT_IMAGE__", "data:image/webp;base64," + ANOKO_CAUGHT)
# 별도 Streamlit 사이드바 프레임: 슬라이더 조절 시 Python 앱을 재실행하지 않음
SETTINGS_HTML = r"""
<!doctype html><html lang="ko"><head><meta charset="utf-8">
<style>
body{font:14px Arial,sans-serif;margin:0;padding:4px 6px;color:#ded9c6;background:#22211e}
label{display:flex;justify-content:space-between;margin-top:13px;gap:5px}
output{font-weight:bold;color:#fff5be;font-variant-numeric:tabular-nums}
input[type=range]{width:100%;accent-color:#ceb980;cursor:pointer;margin-top:8px}
small{display:block;line-height:1.5;color:#aaa38f;margin-top:10px}
</style></head><body>
<b>BACKROOMS v0.3.1 · 움직임 설정</b>
<label for="amount">화면 흔들림 <output id="amountOut">3.0 cm</output></label>
<input id="amount" type="range" min="0" max="10" step="0.1" value="3.0">
<label for="rate">흔들림 속도 <output id="rateOut">1.6 회/초</output></label>
<input id="rate" type="range" min="0" max="10" step="0.1" value="1.6">
<label for="volume">발소리 음량 <output id="volumeOut">45%</output></label>
<input id="volume" type="range" min="0" max="300" step="1" value="45">
<small>게임 화면 밖의 설정이야. 슬라이더를 변경하면 게임 재시작 없이 즉시 적용돼. 발소리가 들리지 않으면 게임 화면 안의 '발소리 켜기'를 눌러줘.</small>
<script>
const a=document.getElementById('amount'),r=document.getElementById('rate'),v=document.getElementById('volume');
function broadcast(){
 document.getElementById('amountOut').textContent=Number(a.value).toFixed(1)+' cm';
 document.getElementById('rateOut').textContent=Number(r.value).toFixed(1)+' 회/초';
 document.getElementById('volumeOut').textContent=v.value+'%';
 const msg={type:'BACKROOMS_V031_SETTINGS',amount:Number(a.value),rate:Number(r.value),volume:Number(v.value)};
 try{for(let i=0;i<window.parent.frames.length;i++)window.parent.frames[i].postMessage(msg,'*');}
 catch(e){console.warn('설정 전달 실패',e);}
}
[a,r,v].forEach(x=>x.addEventListener('input',broadcast));
window.addEventListener('message',e=>{if(e.data?.type==='BACKROOMS_V031_REQUEST_SETTINGS')broadcast();});
broadcast();
</script></body></html>
"""
# 캠코더 설정은 별도 iframe으로 관리해 Streamlit 재실행 없이 실시간 적용
CAMERA_SETTINGS_HTML = r"""
<!doctype html><html lang="ko"><head><meta charset="utf-8">
<style>
body{font:14px Arial,sans-serif;margin:0;padding:4px 6px;color:#ded9c6;background:#22211e}
label{display:flex;justify-content:space-between;margin-top:12px;gap:7px}
output{font-weight:bold;color:#fff5be;font-variant-numeric:tabular-nums}
input[type=range]{width:100%;accent-color:#ceb980;cursor:pointer;margin-top:7px}
small{display:block;line-height:1.55;color:#aaa38f;margin-top:9px}
button{background:#454034;color:#fff5be;border:1px solid #827759;border-radius:5px;cursor:pointer;padding:7px 10px;margin-top:11px}
</style></head><body>
<b>🎥 캠코더 셰이더 설정 (Q키 ON일 때 적용)</b>
<label for="noise">노이즈 강도 <output id="noiseOut"></output></label>
<input id="noise" type="range" min="0" max="50" step="0.5" value="8.5">
<label for="scan">주사선 강도 <output id="scanOut"></output></label>
<input id="scan" type="range" min="0" max="30" step="0.5" value="4">
<label for="blur">흐림 강도 <output id="blurOut"></output></label>
<input id="blur" type="range" min="0" max="300" step="5" value="100">
<label for="vignette">비네트 강도 <output id="vignetteOut"></output></label>
<input id="vignette" type="range" min="0" max="100" step="1" value="30">
<label for="desaturation">색상 탈채도 <output id="desaturationOut"></output></label>
<input id="desaturation" type="range" min="0" max="100" step="1" value="12">
<button id="reset" type="button">기본값 복원</button>
<small>수치를 변경하면 게임을 초기화하지 않고 즉시 적용돼. Q키로 효과를 켠 뒤 비교해 봐.</small>
<script>
const spec=[
 {id:'noise',defaultValue:8.5,scale:100},
 {id:'scan',defaultValue:4,scale:100},
 {id:'blur',defaultValue:100,scale:100},
 {id:'vignette',defaultValue:30,scale:100},
 {id:'desaturation',defaultValue:12,scale:100}
];
function broadcast(){
 const d={type:'BACKROOMS_V033_CAMERA_SETTINGS'};
 for(const item of spec){
  const el=document.getElementById(item.id);
  const value=Number(el.value);
  document.getElementById(item.id+'Out').textContent=value.toFixed(item.id==='noise'||item.id==='scan'?1:0)+'%';
  d[item.id]=value/item.scale;
 }
 try{
  for(let i=0;i<window.parent.frames.length;i++){
   window.parent.frames[i].postMessage(d,'*');
  }
 }catch(e){console.warn('캠코더 설정 전달 실패',e);}
}
spec.forEach(item=>document.getElementById(item.id).addEventListener('input',broadcast));
document.getElementById('reset').addEventListener('click',()=>{
 spec.forEach(item=>{document.getElementById(item.id).value=item.defaultValue;});
 broadcast();
});
window.addEventListener('message',e=>{
 if(e.data?.type==='BACKROOMS_V033_REQUEST_CAMERA_SETTINGS')broadcast();
});
broadcast();
</script></body></html>
"""

if not fbx_path.is_file():
    st.warning("woodman4.fbx 파일을 app.py와 같은 디렉토리에 업로드해야 3D 마네킹이 표시됩니다.")

with st.sidebar:
    st.subheader("🎛️ 이동 효과 설정")
    st.caption("설정은 게임 바깥에 표시되며 변경 시 게임이 초기화되지 않습니다.")
    components.html(SETTINGS_HTML, height=300, scrolling=False)
    st.subheader("🎥 캠코더 화면 효과 설정")
    st.caption("Q키가 켜져 있을 때 적용 · 변경 시 게임 재시작 없음")
    components.html(CAMERA_SETTINGS_HTML, height=465, scrolling=False)

components.html(HTML, height=740, scrolling=False)
