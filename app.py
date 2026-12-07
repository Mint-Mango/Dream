# BACKROOMS v0.4.1 — FBX 초기화 순서 및 배포 오류 수정
# GitHub에는 이 app.py 전체 파일을 올려야 합니다. 일부 코드만 붙여넣지 마세요.
from pathlib import Path
import base64
import streamlit as st
import streamlit.components.v1 as components

FBX_PATH = Path(__file__).resolve().parent / "woodman4.fbx"
# FBX가 없어도 Streamlit 페이지를 실행할 수 있게 안전하게 읽습니다.
try:
    WOODMAN_FBX_BASE64 = base64.b64encode(FBX_PATH.read_bytes()).decode("ascii") if FBX_PATH.is_file() else ""
except OSError:
    WOODMAN_FBX_BASE64 = ""

st.set_page_config(page_title="Backrooms Exploration", page_icon="🎮", layout="wide")
st.title("BACKROOMS | Level 0 — v0.4.1")
st.caption("v0.4.1 · WASD 이동 · Shift 달리기 · Space 점프 · Q 캠코더 · T 시간정지 · 마우스 드래그 시점 회전 · R 재시작 · V 1인칭/3인칭 · 페이지 사이드바에서 이동 효과 조절")

HTML = r"""
<!doctype html><html lang="ko"><head><meta charset="utf-8">
<style>
html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#211f19;font-family:Arial,sans-serif}
#game{position:relative;width:100%;height:100vh;outline:none}
#hud{position:absolute;top:15px;left:15px;color:#eee8d2;background:#171610cc;padding:12px 16px;border-radius:7px;line-height:1.7;font-size:13px;pointer-events:none}
#status{position:absolute;top:15px;right:15px;color:#eee8d2;background:#171610cc;padding:10px 14px;border-radius:7px;font-size:13px;pointer-events:none}
#caught{display:none;position:absolute;inset:0;background:rgba(0,0,0,.88);align-items:center;justify-content:center;z-index:20;pointer-events:none}#caught img{max-width:72%;max-height:83%;object-fit:contain;border-radius:7px}#caught.active{display:flex}#cross{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);color:#28251b;font-size:22px;pointer-events:none}

#avatarNote{position:absolute;left:15px;bottom:16px;background:#171610cc;color:#ede4bb;padding:7px 11px;border-radius:6px;font-size:12px;pointer-events:none;z-index:9}
#audioStart{position:absolute;top:132px;left:15px;z-index:10;background:#30291c;color:#ffefc1;border:1px solid #8d8255;border-radius:6px;padding:8px 12px;cursor:pointer;font-size:12px}
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.1/examples/jsm/"
  }
}
</script>
</head><body>
<div id="game" tabindex="0"></div><div id="cross">+</div>
<div id="hud"><b>BACKROOMS / LEVEL 0 — v0.4.1</b><br>WASD: 이동 · SHIFT: 달리기<br>SPACE: 점프 · 마우스 드래그: 시점<br>Q: 캠코더 ON/OFF · T: 시간 정지<br>R: 시작 지점으로 복귀 · V: 1/3인칭</div>
<div id="status">v0.4.1 | WALK | CAM OFF</div>
<div id="avatarNote">목제 마네킹 모델 불러오는 중…</div>

<button id="audioStart" type="button">🔊 발소리 켜기 (클릭)</button>
<div id="caught"><img src="__CAUGHT_IMAGE__" alt="아노코에게 잡힘"></div>
<script type="module">
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';

const N=49, CELL=8, WORLD=N*CELL, HALF=WORLD/2, CEILING=3.45;
const EYE=1.55, RADIUS=0.24, WALK=4.25, RUN=8.6, JUMP=5.4, GRAVITY=17;
const scene=new THREE.Scene();
scene.background=new THREE.Color(0x99916d);
scene.fog=new THREE.Fog(0x99916d,24,100);
const camera=new THREE.PerspectiveCamera(76,1,0.05,125);
camera.position.set(0,EYE,0); camera.rotation.order='YXZ';
const thirdCamera=new THREE.PerspectiveCamera(76,1,0.05,125);
let thirdPerson=false;
const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.outputColorSpace=THREE.SRGBColorSpace;
const host=document.getElementById('game');host.appendChild(renderer.domElement);
const status=document.getElementById('status');
scene.add(new THREE.AmbientLight(0xffe7a3,0.95));
// v0.4.1: 업로드된 woodman4.fbx를 브라우저에서 직접 파싱.
// FBX는 app.py와 같은 디렉토리에서 Python이 읽어 넣으므로 별도 URL 서버가 필요 없다.
const avatarRoot=new THREE.Group();
scene.add(avatarRoot);
avatarRoot.visible=false;
const avatarNote=document.getElementById('avatarNote');
let avatarModel=null;
let avatarAnimator=null;
let avatarCycle=0;
const AVATAR_HEIGHT=1.72;
const AVATAR_HEADING_OFFSET=0; // 모델 방향이 반대로 보일 경우 Math.PI로 변경

function avatarPivot(mesh, root, parent=null){
 const bbox=new THREE.Box3().setFromObject(mesh);
 if(bbox.isEmpty())return null;
 const jointWorld=new THREE.Vector3((bbox.min.x+bbox.max.x)/2,bbox.max.y,(bbox.min.z+bbox.max.z)/2);
 const joint=new THREE.Group();
 root.add(joint);joint.position.copy(root.worldToLocal(jointWorld.clone()));
 if(parent)parent.attach(joint); // 월드 변환 보존
 return joint;
}
function buildJointAnimation(model){
 const named=new Map();
 const normalized=name=>name.toLowerCase().replace(/[^a-z0-9]/g,'');
 model.traverse(o=>{if(o.isMesh && !o.isSkinnedMesh)named.set(normalized(o.name),o);});
 const get=name=>named.get(normalized(name));
 const swing={arms:[],legs:[]};
 for(const side of ['L','R']){
  const armUpper=get('arm.up.'+side),armLower=get('arm.low.'+side);
  const legUpper=get('leg.up.'+side),legLower=get('leg.low.'+side);
