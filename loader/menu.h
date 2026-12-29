// Render one 240-pixel scanline. The host preview uses this exact UI.
enum Page {LIBRARY,CONFIRM,VERIFY,ERROR_PAGE};
enum Action {SKIP,REDRAW,RELOAD,RUN};
static enum Page page;
static unsigned selected;
static const char *notice;

static enum Action action(int k){
    if(k=='R')return RELOAD;
    if(k=='B'||page==ERROR_PAGE){page=LIBRARY;return REDRAW;}
    if(!count)return SKIP;
    if(k=='E'){
        if(page==CONFIRM)return RUN;
        page=CONFIRM;return REDRAW;
    }
    if(page!=LIBRARY)return SKIP;
    switch(k){
        case 'W':selected=(selected+count-1)%count;break;
        case 'S':selected=(selected+1)%count;break;
        case 'A':selected=selected>=4?selected-4:0;break;
        case 'D':selected=selected+4<count?selected+4:count-1;break;
        default:return SKIP;
    }
    return REDRAW;
}
static void sizeLabel(const File *f,int y,uint16_t color){
    char size[16];
    strcpy(decimal(size,(f->size+1023)/1024)," KB");
    label(226-6*strlen(size),y,size,color);
}
static void paint(void){
    char hint[24];
    char *end=decimal(hint,count);
    strcpy(end,truncated?" RAM / LIMIT":count==1?" RAM APP":" RAM APPS");
    headerBar("BINDECK",hint);
    if(!count){
        label(12,56,notice,GOLD);
        label(12,73,"/FIRMWARE/*.BIN",MUTED);
        label(8,123,"R  RESCAN CARD",MINT);
        return;
    }
    const File *f=&files[selected];
    if(page==LIBRARY){
        unsigned top=(selected/4)*4;
        for(unsigned i=top;i<count&&i<top+4;i++){
            int y=29+22*(i-top);
            bool on=i==selected;
            rect(6,y,226,20,on?MINT:BAR);
            rect(10,y+6,3,8,on?BG:BLUE);
            text(19,y+6,files[i].name,on?BG:SNOW,1,26);
            sizeLabel(&files[i],y+6,on?BG:SKY);
        }
        rect(235,29,2,86,DEEP);
        rect(235,29+78*selected/(count>1?count-1:1),2,8,MINT);
        label(8,123,"W/S MOVE   ENTER OPEN   R RESCAN",SNOW);
        return;
    }
    label(10,35,page==VERIFY?"VERIFYING IMAGE":page==CONFIRM?"LAUNCH IN RAM?":"CANNOT LAUNCH",
          page==ERROR_PAGE?PINK:MINT);
    rect(8,51,224,26,BAR);
    text(13,60,f->name,SNOW,1,27);
    sizeLabel(f,60,SKY);
    label(10,88,page==VERIFY?"CHECKSUM + SHA256":page==ERROR_PAGE?notice:"ONLY RUN APPS YOU TRUST",GOLD);
    label(10,102,page==VERIFY?"KEEP THE CARD INSERTED":"NO FLASH WRITES BY BINDECK",MUTED);
    if(page!=VERIFY)label(8,123,page==CONFIRM?"ENTER RUN    BACKSPACE CANCEL":"BACKSPACE RETURN    R RESCAN",SNOW);
}
