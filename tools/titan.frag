#version 330
uniform sampler2D sky;
uniform float angle,spin,bank,yaw,tilt;

uniform float radius;
out vec4 frag;
const float PI=3.14159265;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
vec3 chrome(vec3 N,vec3 p){
 vec3 r=reflect(vec3(0,0,-1),normalize(N));
 vec2 uv=vec2(atan(r.x,r.z)/6.283+.5,.50-.49*r.y);
 vec3 env=textureLod(sky,uv,2.1).rgb;
 float h=r.y;
 vec3 m=mix(vec3(.23,.22,.26),vec3(.53,.48,.43),smoothstep(-.86,-.18,h));
 m=mix(m,vec3(.18,.20,.27),smoothstep(-.22,-.15,h));
 m=mix(m,vec3(.65,.68,.77),smoothstep(-.04,.74,h));
 m+=.28*(env-.48);
 m+=vec3(.6,.64,.78)*exp(-pow(abs(h-.38)*9.,3.))*smoothstep(-.52,.38,r.x);
 m+=vec3(.97,.64,.3)*exp(-pow(abs(h+.43)*8.,2.))*pow(max(0.,-r.x),4.);
 m+=vec3(.75,.85,1.)*pow(max(0.,dot(r,normalize(vec3(-.6,.6,.35)))),24.);
 m+=vec3(.8,.87,1.)*pow(max(0.,dot(r,normalize(vec3(.2,.48,-.9)))),80.);
 m+=vec3(.65,.39,.19)*pow(max(0.,dot(r,normalize(vec3(.85,-.35,.35)))),15.);
 m+=.45*pow(1.-p.z,3.);
 return m;
}
float panel(vec3 p){
 float h=abs(p.y);
 float longitude=atan(p.x,p.z);
 float notch=.09*(1.-smoothstep(.26,.41,h));
 float u=abs(fract(longitude*6./(2.*PI)+notch)-.5);
 float lat=mix(.78,.86,smoothstep(.22,.40,u));
 return min(abs(h-lat),h<lat?u*.91:1.);
}
void main(){
 vec2 uv=(gl_FragCoord.xy-vec2(radius+2.))/radius;
 uv.y=-uv.y;
 float l=length(uv);
 if(l>=1.) {frag=vec4(0.);return;}
 vec3 n=vec3(uv,sqrt(1.-l*l));
 vec3 p=n; p.xy=rot(bank)*p.xy;

 p.yz=rot(-tilt)*p.yz;
 // One rigid local coordinate system for the armour, socket and lens.
 vec3 local=p;
 local.xz=rot(p.y>0.?yaw:-angle)*p.xz;
 float d=panel(local);
 float h=abs(p.y);
 float a=atan(p.x,p.z);
 float edging=min(d,abs(h-.186));
 vec3 grad=vec3(dFdx(edging),-dFdy(edging),0.)*radius;
 vec3 N=n-grad*.34*exp(-abs(edging-.016)*92.);
 vec3 col=chrome(N,n);
 col*=.95+.065*cos(floor(atan(local.x,local.z)*6./(2.*PI)+.5)*PI);
 col*=mix(.12,1.,smoothstep(.004,.012,edging));
 if(h<.19){
  float t=sign(p.y);
  float q=abs(h-.088);
  float m=fract((a+t*spin)*2.86479);
  float stripe=smoothstep(.08,.14,m)*(1.-smoothstep(.66,.72,m));
  col=chrome(n+vec3(0.,t*.38*sign(q-.06),0.),n)*.57;
  if(q<.073) col=vec3(.009,.027,.039)+.057*col;
  if(q<.046){
   col=vec3(.0,.39,.48)+stripe*vec3(.03,.54,.56);
   col+=vec3(.52,.75,.72)*stripe*exp(-q*43.);
   col*=1.-.7*smoothstep(.028,.046,q);
  }
  col+=vec3(0.,.32,.37)*exp(-q*22.);
 }
 col+=vec3(0.,.13,.15)*exp(-abs(h-.11)*15.);
 if(p.y<-.3&&p.y>-.39&&abs(fract(atan(local.x,local.z)*6./(2.*PI)+.5)-.5)<.046)
  col=vec3(.07,.93,1.);
 vec3 eye=vec3(0.,.535,sqrt(1.-.535*.535));
 vec2 w=vec2(local.x,local.y*eye.z-local.z*eye.y);
 vec3 axis=eye;
 axis.xz=rot(-yaw)*axis.xz;
 axis.yz=rot(tilt)*axis.yz;
 axis.xy=rot(-bank)*axis.xy;
 float r=length(w);
 if(dot(local,eye)>.90 && r<.272){
  vec3 rim=normalize(n+normalize(n-axis)*(r>.224?.7:-.55));
  col=chrome(rim,n)*.72;
  if(r>.254)col*=.13;
  if(r<.193)col=vec3(.012,.025,.048)+.19*chrome(rim,n);
  if(r<.167){
   float b=r;
   float spokes=sin(atan(w.x,w.y)*52.)*.06+.93;
   col=vec3(.006,.026,.057)+vec3(.015,.39,.58)*spokes*exp(-abs(b-.112)*64.);
   col+=vec3(0.,.68,.93)*exp(-b*b*125.);
   col+=vec3(.85,1.,1.)*(1.-smoothstep(.032,.057,b));
   col+=vec3(.65,.87,1.)*exp(-dot(w-vec2(-.047,.07),w-vec2(-.047,.07))*1350.);
  }
 }
 if(dot(local,eye)>.88)col+=vec3(.0,.18,.24)*exp(-r*r*25.);
 frag=vec4(col,1.);
}
