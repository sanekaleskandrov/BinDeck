#include <stdio.h>
#include <stdlib.h>
#undef NDEBUG
#include <assert.h>
#include "loader/board.h"
static bool sector(uint32_t n,uint8_t* out){return false;}
#include "loader/fat.h"
#include "loader/display.h"
#include "loader/menu.h"
static void capture(const char *name){
    FILE *p=fopen(name,"wb");assert(p);
    for(scan=0;scan<135;scan++){
        paint();
        if(fwrite(row,2,240,p)!=240)abort();
    }
    fclose(p);
}
int main(void){
    const File sample[]={
        {2,248096,"GD-RAM.bin"},{3,84672,"FRL-RAM.bin"},
        {4,215296,"WC-RAM.bin"},{5,173680,"VC3D.bin"},{6,32656,"SA-ADV.bin"}
    };
    notice="NO RAM APPS IN /FIRMWARE";capture("empty.rgb");
    assert(action('E')==SKIP && action('R')==RELOAD);
    memcpy(files,sample,sizeof sample);count=sizeof sample/sizeof *sample;
    action('W');assert(selected==4);action('S');assert(selected==0);
    action('D');assert(selected==4);action('A');assert(selected==0);
    action('S');capture("library.rgb");
    assert(action('E')==REDRAW && page==CONFIRM);
    capture("launch.rgb");
    assert(action('B')==REDRAW && page==LIBRARY);
    action('E');assert(action('E')==RUN);
    page=VERIFY;capture("verify.rgb");
    page=ERROR_PAGE;notice="INTEGRITY CHECK FAILED";capture("error.rgb");
    assert(action('E')==REDRAW && page==LIBRARY);
}
