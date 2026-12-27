#include "sea.h"
#define HIST(i) (MEM[i]>>8)
static void put(int i,int a){ MEM[i]=(MEM[i]&255)|(a<<8); }
static int tagged(void){return HIST(0)==70&&HIST(1)==57&&HIST(2)==57&&HIST(3)==2;}
static volatile H* find(int k){
 for(int j=0;j<256;j++)if(VAR[2*j]==k)return VAR+2*j+1;
 return 0;
}
// Common.MapFlag* sets each GET_MAP and its PASS_MAP group together.
// Use only the destination snapshot. Other visited nodes may be on a
// different route or later in the story. NovelEnd clears the room flags.
static void restoreDecks(void){
 static const H groups[][7]={
  {13425,643,644,61846},                   // A: A31 A32 A_01
  {13426,369,370,19138,19139,11839},       // B: A11 A12 B11 B12 B_01
  {13427,506,19275,60983,27366,27367,27368}, // C: A21 B21 C21_0 C_01..03
  {13429,58422}                            // E: E_03
 };
 for(int i=0;i<4;i++){
  volatile H *map=find(groups[i][0]);
  if(!map||!*map)continue;
  for(int j=1;j<7&&groups[i][j];j++){
   volatile H *p=find(groups[i][j]);
   if(p)*p=1;
  }
 }
}
static void capture(int n,int load){
 if(!tagged()){
  if(load)return;
  for(int j=0;j<500;j++)if((j<469||j>=475)&&HIST(j))return;
  put(0,70);put(1,57);put(2,57);put(3,2);
 }
 int h=4+(n>>3),bit=1<<(n&7);
 if(load&&!(HIST(h)&bit))return;
 for(int j=0;j<7;j++){
  int index=12+n*7+j,b=0;
  for(int i=0;i<8;i++){
   volatile H *p=find(ids[8*j+i]);if(!p)continue;
   if(load)*p=(HIST(index)>>i)&1;
   else if(*p)b|=1<<i;
  }
  if(!load)put(index,b);
 }
 for(int j=0;j<2;j++){
  volatile H *p=find(extras[j]);if(!p)continue;
  int q=453+8*j+(n>>3);
  if(load)*p=!!(HIST(q)&bit);
  else put(q,(HIST(q)&~bit)|(*p?bit:0));
 }
 if(load)restoreDecks();
 else put(h,HIST(h)|bit);
}
static const U finals[]={61,62,34,44,46,52};
static int seen(int n){
#ifdef TEST
 return 1;
#endif
 if(!n||(tagged()&&(HIST(4+(n>>3))&(1<<(n&7)))))return 1;
 for(int j=0;j<6;j++)if(finals[j]==n&&B(SAVED_ENDS+j)==1)return 2;
 int pg=older[n];if(pg<4000&&(MEM[pg>>3]&(1<<(pg&7))))return 3;
 return 0;
}
#ifdef USA
#define SCRATCH 0x21b2000
#else
#define SCRATCH 0x23b8000
#endif
#define CAN ((H*)(SCRATCH+0x7000))
static void box(int x,int y,int w,int h,int c){
 for(int j=y;j<y+h;j++)if((W)j<192)
 for(int i=x;i<x+w;i++)if((W)i<256){
  int k=(j>>3)*512+(i>>3)*16+(j&7)*2+((i>>2)&1),s=(i&3)*4;
  CAN[k]=(CAN[k]&~(15<<s))|(c<<s);
 }
}
static void label(int x,int y,int id,int color){
 for(const U *p=labs[id];*p;p++){
  int t=*p-1;
  for(int j=0;j<14;j++)for(int i=0;i<12;i++)if(glyph[t][j]&(1<<i))box(x+i,y+j,1,1,color);
  x+=narrow[t]?6:12;
 }
}
static int delta(int x){return x<0?-x:x;}
static int move(int n,int k){
 int best=99999,to=n;
 for(int i=0;i<63;i++){
  int dx=points[i][0]-points[n][0],dy=points[i][1]-points[n][1];
  int score=delta(dy)*300+delta(dx);
  if((k==64&&dy<0)||(k==128&&dy>0)||(dy==0&&((k==16&&dx>0)||(k==32&&dx<0)))){
   if(score<best){to=i;best=score;}
  }
 }
 return to;
}
#include "video23.h"
static int menu(void){
 W ime=R(IO+0x208);R(IO+0x208)=0;frame();
 State *states=(State*)(SCRATCH+0xd800);
 setup(states,0,0);setup(states+1,1,0);
 int n=0,confirm=0,last=1023,hold=0,result=0;
 for(int i=1;i<63;i++)if(seen(i)&&points[i][1]>=points[n][1])n=i;

#ifdef TEST
 n=0;
#endif
 draw(n,0);R(IO)=0x10100;R(IO+4096)=0x10100;
 for(;;){
  frame();int k=KEY,f=k&~last;hold=k==last?hold+1:0;last=k;
  if(hold>21){f|=k&240;hold=16;}
  if(!f)continue;
  int before=n,old=confirm;
  if(f&2){if(!confirm)break;confirm=0;}
  else if(f&1){if(seen(n)!=1)continue;if(confirm){result=101+n;break;}confirm=1;}
  else if(!confirm)n=move(n,f&240);
  if(before!=n||old!=confirm)draw(n,confirm);
 }
 while(KEY&3)frame();
 frame();R(IO)=0;R(IO+4096)=0;setup(states+1,1,1);setup(states,0,1);R(IO+0x208)=ime;
 return result;
}
__attribute__((section(".entry"))) int entry(W unused,int cmd){
 if(VAR[0]!=0x2ec6)return 101;
 if(cmd==0x6000){
 int result=menu();
 VAR[1]=result>101?result:0;
 return result;}
 else if(cmd>=0x6100&&cmd<0x613f)capture(cmd-0x6100,0);
 else if(cmd>=0x6200&&cmd<0x623f)capture(cmd-0x6200,1);
 return 0;
}
