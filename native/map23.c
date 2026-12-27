typedef unsigned char U;
typedef unsigned short H;
typedef unsigned int W;
#define R(a) (*(volatile W*)(a))
#define S(a) (*(volatile H*)(a))
#define B(a) (*(volatile U*)(a))
#define IO 0x4000000
#ifdef USA
#define MEM ((volatile H*)0x234cbc4)
#define VAR ((volatile H*)0x21ce088)
#define SAVED_ENDS 0x2351188
#else
#define SAVED_ENDS 0x2355e00
#define MEM ((volatile H*)0x235183c)
#define VAR ((volatile H*)0x21d2bc8)
#endif
#define KEY (~S(IO+0x130)&1023)
#define COLOR(r,g,b) ((r)|((g)<<5)|((b)<<10))
static inline void frame(void){while(S(IO+6)>=192){}while(S(IO+6)<192){}}
#include "map23.h"
