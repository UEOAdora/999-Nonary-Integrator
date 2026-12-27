static int ink(int i){return !seen(i)?1:points[i][2]==4?5:points[i][2]==3?4:points[i][2]==2?3:2;}
static void clear(void){for(int i=0;i<12288;i++)CAN[i]=0;}
static void seaBG(void){
 for(int y=0;y<160;y++)for(int x=0;x<64;x++){
  int v=sea[(y>>1)*64+x];
  CAN[(y>>3)*512+(y&7)*2+(x>>1)*16+(x&1)]=(v&15)*17+(v>>4)*4352;
 }
}
static void rect(int x,int y,int w,int h,int c,int bg){
 box(x,y,w,h,c);box(x+1,y+1,w-2,h-2,bg);
}
static void line(int x,int y,int u,int v,int m,int c){
 box(x,y,1,m-y,c);box(x<u?x:u,m,delta(x-u)+1,1,c);box(u,m,1,v-m,c);
}
static int brief(int i){return points[i][0]*3/8+6;}
// Assemble all tiles and palette choices offscreen. Commit only at VBlank.
#define ATTR ((H*)(SCRATCH+0xd000))
static void present(W base,int sub){
 frame();
 volatile W *dst=(volatile W*)base;
 const W *src=(const W*)CAN;
 for(int j=0;j<6144;j+=8){
  W a=src[j],b=src[j+1],c=src[j+2],d=src[j+3],e=src[j+4],f=src[j+5],g=src[j+6],h=src[j+7];
  dst[j]=a;dst[j+1]=b;dst[j+2]=c;dst[j+3]=d;dst[j+4]=e;dst[j+5]=f;dst[j+6]=g;dst[j+7]=h;
 }
 if(sub)for(int j=0;j<384;j++)dst[6144+j]=((W*)ATTR)[j];
}
static void info(int n,int confirm){
 clear();
 box(0,0,256,192,7);box(108,0,148,192,6);
 box(0,0,256,21,0);box(0,20,256,1,12);
 label(29,3,147,3);
 int mask=seen(n)?crew[n]:0;
 label(158,3,seen(n)?mask?163:148:152,seen(n)?4:1);
 for(int i=0;i<sizeof(edges)/2;i++){
  int a=edges[i][0],b=edges[i][1],y=20+points[a][1]*5,v=20+points[b][1]*5;
  line(brief(a),y,brief(b),v,b==48&&a==25?v-2:y+2,seen(a)&&seen(b)?12:9);
 }
 for(int i=0;i<63;i++)box(brief(i)-2,19+points[i][1]*5,5,3,ink(i));
 int cx=brief(n),cy=20+points[n][1]*5;
 rect(cx-5,cy-3,11,7,4,0);box(cx-2,cy-1,5,3,4);
 for(int j=0;j<9;j++){
  int x=120+(j%3)*48,y=32+(j/3)*40,active=seen(n)&&(!mask||(mask&(1<<j)));
  rect(x-2,y-2,36,36,active?(mask?4:12):9,0);
  if(!active){if(!seen(n))label(x+10,y+9,142,9);else box(x+12,y+15,8,2,9);continue;}
  int f=j;
  for(int k=0;k<32;k++)for(int l=0;l<8;l++){
   int d=k*16+l*2;
   CAN[((y+k)>>3)*512+(x/8+l/2)*16+(k&7)*2+(l&1)]=heads[f][d]|(heads[f][d+1]<<8);
   ATTR[((y+k)>>3)*32+x/8+l/2]=(((y+k)>>3)*32+x/8+l/2)|((f+1)<<12);
  }
 }
 box(108,151,148,41,0);
 label(118,155,confirm?159:seen(n)?n:64,confirm?4:2);
 label(118,173,confirm?160:seen(n)==1?74:seen(n)?143:139,3);
 present(0x6200000,1);
}
static void draw(int n,int confirm){
 clear();seaBG();
 int top=points[n][1]-2;if(top<1)top=1;if(top>29)top=29;
 for(int i=0;i<sizeof(edges)/2;i++){
  int a=edges[i][0],b=edges[i][1],x=points[a][0],y=(points[a][1]-top)*26+34,u=points[b][0],v=(points[b][1]-top)*26+34;
  int mid=y+13,c=seen(a)&&seen(b)?14:10;
  if(b==48&&a==25)mid=v-13;
  line(x+1,y+1,u+1,v+1,mid+1,0);line(x,y,u,v,mid,c);
 }
 for(int i=0;i<63;i++){
  int x=points[i][0],y=(points[i][1]-top)*26+34,s=seen(i),kind=points[i][2];
  if(y<20||y>144)continue;
  int c=ink(i),w=s?42:24;
  if(i==n){box(x-w/2-2,y-11,w+5,23,4);c=4;}
  rect(x-w/2,y-9,w+1,19,c,i==n?6:0);
  int id=s?76+i:142,len=0;while(labs[id][len])len++;
  label(x-len*(narrow[labs[id][0]-1]?3:6),y-7,id,c);
  if(i==n){
   box(x-w/2-5,y-2,3,5,4);box(x+w/2+3,y-2,3,5,4);
  }
 }
 box(0,0,256,19,0);box(0,19,256,1,12);box(0,153,256,39,0);box(0,153,256,1,12);
 label(7,2,155,4);
#ifdef TEST
 label(72,2,75,5);
#endif
 label(139,2,68,2);label(180,2,69,3);label(219,2,70,4);
 int s=seen(n);
 label(7,155,s==3?143:s==2?67:points[n][2]==4?67:67+points[n][2],s?3:1);
 label(66,155,s?n:64,s?2:4);
 label(7,174,confirm?146:s>1?71:s?65:161,confirm?4:2);
 present(0x6000000,0);
 for(int i=0;i<768;i++)ATTR[i]=i;
 info(n,confirm);
}
static const H colors[16]={COLOR(0,1,3),COLOR(13,17,21),COLOR(30,31,31),COLOR(7,30,27),COLOR(31,23,6),COLOR(31,8,12),COLOR(2,5,9),COLOR(0,1,5),COLOR(0,2,8),COLOR(0,4,12),COLOR(1,7,15),COLOR(1,10,18),COLOR(2,14,21),COLOR(5,19,25),COLOR(11,25,30),COLOR(25,31,31)};
typedef struct {W prev,bright,bank,bg,blend;H pal[160];} State;
static void setup(State *s,int sub,int restore){
 W io=IO+sub*4096,p=0x5000000+sub*1024,bank=IO+0x241+sub;
 volatile H *v=(volatile H*)(0x6000000+sub*0x200000),*bak=(volatile H*)(SCRATCH+sub*0xe000);
 if(!restore){
 s->prev=R(io);s->bright=S(io+0x6c);s->bank=B(bank);s->bg=R(io+8);s->blend=S(io+0x50);
 R(io)=0;
 for(int i=0;i<13312;i++)bak[i]=v[i];
 for(int i=0;i<160;i++){s->pal[i]=S(p+2*i);S(p+2*i)=i<16?colors[i]:palettes[(i>>4)-1][i&15];}
 for(int i=0;i<768;i++)v[12288+i]=i;
 S(io+0x6c)=0;S(io+0x50)=0;S(io+8)=12<<8;R(io+16)=0;
 }else{
 R(io)=0;for(int i=0;i<13312;i++)v[i]=bak[i];
 for(int i=0;i<160;i++)S(p+2*i)=s->pal[i];
 R(io+8)=s->bg;S(io+0x50)=s->blend;S(io+0x6c)=s->bright;R(io)=s->prev;
 }
}
