#include "sd.h"
#include "fat.h"
#include "display.h"
#include "rom/sha.h"

static SHA_CTX hash;
static bool hashOK;
static void hashStart(void){
    hashOK=ets_sha_init(&hash,SHA2_256)==ETS_OK && ets_sha_starts(&hash,0)==ETS_OK;
}
static void hashData(uint8_t *p,unsigned n){
    if(hashOK)ets_sha_update(&hash,p,n,false);
}
static bool hashFinish(uint8_t *digest){
    return hashOK && ets_sha_finish(&hash,digest)==ETS_OK;
}
static unsigned revision(void){
    uint32_t lo=REG(0x60007050),hi=REG(0x60007058);
    unsigned minor=(lo>>18)&7;
    if(!minor && (REG(0x6000706c)&3)==1 && ((lo>>24)&7)==1)return 0;
    return ((hi>>24)&3)*100+((hi>>23)&1)*8+minor;
}
static void placeWords(uint32_t address,const uint32_t *p,unsigned n){
    volatile uint32_t *dest=(volatile uint32_t*)address;
    while(n--)*dest++=*p++;
}
#include "image.h"
#include "menu.h"

static void refresh(void){
    selected=0;count=0;page=LIBRARY;notice="READING MICROSD";
    draw(false);
    if(!startSD()||!mount()){notice="CHECK FAT32 MICROSD";return;}
    if(!list()){count=0;notice="CHECK /FIRMWARE FOLDER";return;}
    unsigned keep=0;
    for(unsigned i=0;i<count;i++){
        File *f=files+i;
        if(equal(f->name,"BD-EN.BIN")||inspect(f)!=RAM)continue;
        if(keep!=i)files[keep]=*f;
        ++keep;
    }
    count=keep;
    notice=count?NULL:"NO RAM APPS IN /FIRMWARE";
}
static void launch(void){
    page=VERIFY;
    draw(false);
    uint32_t target;
    ets_sha_enable();
    int status=loadChecked(&files[selected],&target);
    ets_sha_disable();
    if(status!=RAM){
        page=ERROR_PAGE;notice=reasons[status];return;
    }
    deselect();feed();
    __asm__ volatile ("memw\nisync\njx %0"::"a"(target):"memory");
    __builtin_unreachable();
}
extern uint8_t bss_start[],bss_end[];
void deck_boot(void){
    memset(bss_start,0,bss_end-bss_start);
    feed();lcdInit();initKeys();
    refresh();draw(false);
    for(;;){
        feed();
        int k=key();
        if(rx()=='!')draw(true);
        if(!k){ets_delay_us(3000);continue;}
        switch(action(k)){
            case RELOAD:refresh();break;
            case RUN:launch();break;
            case SKIP:continue;
            default:break;
        }
        draw(false);
    }
}
