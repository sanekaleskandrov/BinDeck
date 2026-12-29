#include "board.h"
#include "display.h"
static int x;
static void paint(void){
    headerBar("HELLO", "RAM DEMO");
    label(10,44,"A / D  MOVE THE BLOCK",SNOW);
    rect(x,72,16,16,MINT);
    label(10,123,"BACKSPACE  REBOOT",MUTED);
}
extern uint8_t bss_start[],bss_end[];
void deck_boot(void){
    memset(bss_start,0,bss_end-bss_start);
    x=112;
    feed();lcdInit();initKeys();draw(false);
    for(;;){
        feed();
        int k=key();
        if(k=='B')software_reset();
        if(k=='A'&&x>=8)x-=8;
        else if(k=='D'&&x<=216)x+=8;
        else {ets_delay_us(3000);continue;}
        draw(false);
    }
}
