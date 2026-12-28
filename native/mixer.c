// Title and in-game mixer. Persist settings on the next game save.
typedef unsigned char U;
typedef unsigned short H;
typedef unsigned int W;
#define REG (*(volatile W*)0x4000000)
#define VCOUNT (*(volatile H*)0x4000006)
#define KEYS (~*(volatile H*)0x4000130 & 255)
#define PAL ((volatile H*)0x5000000)
#define VRAM ((volatile H*)0x6000000)
#define LEVEL ((volatile U*)0x23af0f0)
#define VOICE_STEPS 30
static void frame(void){while(VCOUNT>=192){}while(VCOUNT<192){}}
static const U glyph[][5]={
 {62,81,73,69,62},{0,66,127,64,0},{98,81,73,73,70},{34,65,73,73,54},{24,20,18,127,16},
 {39,69,69,69,57},{62,73,73,73,48},{1,113,9,5,3},{54,73,73,73,54},{6,73,73,73,62},
 {126,9,9,9,126},{127,73,73,73,54},{62,65,65,65,34},{127,65,65,34,28},{127,73,73,73,65},
 {127,9,9,9,1},{62,65,73,73,122},{127,8,8,8,127},{0,65,127,65,0},{32,64,65,63,1},
 {127,8,20,34,65},{127,64,64,64,64},{127,2,12,2,127},{127,4,8,16,127},{62,65,65,65,62},
 {127,9,9,9,6},{62,65,81,33,94},{127,9,25,41,70},{38,73,73,73,50},{1,1,127,1,1},
 {63,64,64,64,63},{31,32,64,32,31},{127,32,24,32,127},{99,20,8,20,99},{3,4,120,4,3},{97,81,73,69,67}
};
static void mix_save(int put);
static H *canvas;
static int last_music=-1;
static void refresh_music(int value){
 if(last_music<0 || last_music>127)return;
 W *audio=*(W**)(LEVEL[3]?0x234c814:0x2351490);
 if(!audio || !*audio)return;
 int fade[2]={(last_music*value+5)/10,0};
 void (*change)(W*,int*)=(void (*)(W*,int*))(*(W**)audio)[0x60/4];
 change(audio,fade);
}
static void rect(int x,int y,int w,int h,int c){
 for(int j=y;j<y+h;j++)for(int i=x;i<x+w;i++){
  int n=(j>>3)*512+(i>>3)*16+(j&7)*2+((i>>2)&1),s=(i&3)*4;
  canvas[n]=(canvas[n]&~(15<<s))|(c<<s);
 }
}
static void text(int x,int y,const char *p,int c,int scale){
 while(*p){
  int k=*p++;
  if(k!=' '){
   const U *ch=glyph[k>='A'?k-'A'+10:k-'0'];
   for(int i=0;i<5;i++)for(int j=0;j<7;j++)if(ch[i]>>j&1)rect(x+i*scale,y+j*scale,scale,scale,c);
  }
  x+=scale*6;
 }
}
static const H colors[]={0x1441,0x7fff,0x7fa2,0x22ff,0x3924,0x28c2};
static void draw(int row,U *v){
 for(int i=0;i<12288;i++)canvas[i]=0;
 text(16,12,"999   AUDIO",2,2);text(189,16,"MIX LEVEL",1,1);
 rect(12,34,232,1,4);
 for(int i=0;i<3;i++){
  int y=49+i*35,c=i==row?3:1;
  if(i==row)rect(10,y-7,236,28,5);
  text(18,y,i==0?"VOICE":i==1?"MUSIC":"SFX",c,2);
  int step=i?11:3;
  for(int j=0;j<(i?10:VOICE_STEPS);j++)
   rect(88+j*step+(i?0:j/5*3),y,i?9:2,14,j<v[i]?(i==row||j>=15?3:2):4);
  char num[4]={v[i]>=10?'0'+v[i]/10:' ','0'+v[i]%10,'0',0};
  text(204,y,num,c,2);
 }
 rect(12,149,232,1,4);
 text(16,160,"UP DOWN   SELECT     LEFT RIGHT   ADJUST",1,1);
 text(16,176,"A  APPLY        B  CANCEL",2,1);
 frame();for(int i=0;i<12288;i++)VRAM[i]=canvas[i];
}
__attribute__((section(".entry"))) void mixer(void){
 if(!LEVEL[4])mix_save(0);
 LEVEL[4]=1; if(!(KEYS&4))return;
 volatile W *ime=(volatile W*)0x4000208,*bg=(volatile W*)0x4000008;
 volatile H *blend=(volatile H*)0x4000050,*light=(volatile H*)0x400006c;
 W interrupts=*ime;*ime=0;
 H *bak=(H*)(LEVEL[3]?0x21b2000:0x23b8000);
 canvas=bak+14336;
 W old=REG,ctrl=*bg;H pal[6],bl=*blend,li=*light;
 frame();REG=0;
 for(int i=0;i<13312;i++)bak[i]=VRAM[i];
 for(int i=0;i<6;i++){pal[i]=PAL[i];PAL[i]=colors[i];}
 for(int i=0;i<768;i++)VRAM[12288+i]=i;
 *light=0;*blend=0;*bg=12<<8;*(volatile W*)0x4000010=0;
 U value[3];for(int j=0;j<3;j++)value[j]=LEVEL[j];
 int row=0,prev=255,initial=value[1];
 draw(row,value);REG=0x10100;
 for(;;){
  frame();int k=KEYS,e=k&~prev;prev=k;
  if(e&2)break;
  if(e&1){for(int j=0;j<3;j++)LEVEL[j]=value[j];mix_save(1);break;}
  if(e&64)row=row?row-1:2;
  if(e&128)row=row==2?0:row+1;
  if(e&16 && value[row]<(row?10:VOICE_STEPS))value[row]++;
  if(e&32 && value[row])value[row]--;
  if(e&240)draw(row,value);
 }
 while(KEYS&7)frame();
 frame();REG=0;
 for(int i=0;i<13312;i++)VRAM[i]=bak[i];
 for(int i=0;i<6;i++)PAL[i]=pal[i];
 *bg=ctrl;*blend=bl;*light=li;REG=old;*ime=interrupts;
 if(initial!=LEVEL[1])refresh_music(LEVEL[1]);
}
__attribute__((section(".scale"))) int scale(int volume,int music){
 if(music)last_music=volume;
 if(!music && volume==256){
  // DSE's response is roughly quadratic. The two voice tracks give us
  // twice the amplitude, so 90 (127/sqrt(2)) preserves the old 150 level.
  // The driver rounds low levels to silence. Use the first five audible
  // steps, then follow the old curve up to 150. At the high end leave
  // about 0.6 dB for overlapping music and effects.
  static const U voice[]={
    0,15,18,24,27,30,36,42,48,54,60,66,72,78,84,
    90,93,96,98,101,103,105,108,110,112,114,116,118,120,122,123
  };
  int v=LEVEL[0];
  if(v>VOICE_STEPS)v=VOICE_STEPS;
  return voice[v];
 }
 if(volume<0 || volume>127)return volume;
 return (volume*LEVEL[music?1:2]+5)/10;
}

// The original game saves the page flags as halfwords. The flowchart
// occupies high bytes 0..468. Reserve 469..474 for MX, levels and checksum.
static void mix_save(int put){
 volatile H *p=(volatile H*)(LEVEL[3]?0x234cbc4:0x235183c)+469;
 U m[6];int occupied=0;
 for(int i=0;i<6;i++){m[i]=p[i]>>8;occupied|=m[i];}
 if(occupied && (m[0]!='M'||m[1]!='X'||m[2]>VOICE_STEPS||m[3]>10||m[4]>10||m[5]!=(201^m[2]^m[3]^m[4])))return;
 if(put){
  // The game stages a separate snapshot before opening the save dialog.
  volatile H *snapshot=p+0x4a40/2;
  m[0]='M';m[1]='X';m[5]=201;
  for(int i=0;i<3;i++){m[i+2]=LEVEL[i];m[5]^=LEVEL[i];}
  for(int i=0;i<6;i++){
   p[i]=(p[i]&255)|(m[i]<<8);
   snapshot[i]=(snapshot[i]&255)|(m[i]<<8);
  }
 }else if(occupied)for(int i=0;i<3;i++)LEVEL[i]=m[i+2];
}
// Place the hint in the spare part of the novel text layer. Skip other
// layouts and remove only our own pixels on close.
static void hint(int active){
 static int painted;
 if(!active&&!painted)return;
 if(*(volatile H*)0x400100a!=0x2e00){painted=0;return;}
 const char *label="SELECT AUDIO";
 for(int j=0;j<12;j++){
  int tile=0x23e + 18+j;
  if(((volatile H*)0x6207000)[19*32+19+j]!=(0xe000|tile))continue;
  volatile W *p=(volatile W*)0x6200000+tile*8;
  for(int y=0;y<8;y++){
   W bits=0x11111111;
   if(label[j]!=' ')for(int x=0;x<5;x++)if(glyph[label[j]-'A'+10][x]>>y&1)
      bits|=(j<6?4:14)<<((x+1)*4);
   if(active){if(!p[y])p[y]=bits;}
   else if(p[y]==bits)p[y]=0;
  }
 }
 painted=active;
}
__attribute__((section(".keys"))) void poll_keys(H *out, W unused, W keys){
 static W prev;
 *out=keys;
 if(!LEVEL[4])return;
 volatile U *menu=(volatile U*)(LEVEL[3]?0x21d3c06:0x21d8606);
 int active=menu[0]==1 && menu[1]==1;
 hint(active);
 if(active && (keys&4) && !(prev&4) && (KEYS&4) && *(volatile W*)0x4000208){
  mixer();
  *out=keys&~255;
 }
 prev=keys;
}
