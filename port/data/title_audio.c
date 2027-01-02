#include "data/title_audio.h"
#include "data/file.h"
#include "data/project.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned word(const uint8_t *p) { return p[0]+256u*p[1]; }
static uint32_t dword(const uint8_t *p) { return word(p)|((uint32_t)word(p+2)<<16); }

static int read_wave(FILE *f,BtpTitleAudio *cue,const uint8_t expected[32])
{
    /* Bound both the file and the RIFF chunks before publishing any samples.
       Accept ordinary PCM WAVE files with optional metadata and odd padding. */
    if (fseek(f,0,SEEK_END)) return 0;
    long length=ftell(f);
    if (length<44 || length>16*1024*1024 || fseek(f,0,SEEK_SET)) return 0;
    size_t size=(size_t)length;
    uint8_t *bytes=malloc(size);
    if (!bytes) return 0;
    size_t start=0,samples=0;
    int valid=0,fmt=0;
    if (fread(bytes,1,size,f)!=size || memcmp(bytes,"RIFF",4) ||
        memcmp(bytes+8,"WAVE",4) || dword(bytes+4)!=size-8) goto done;
    BtpDigest hash;uint8_t actual[32];
    btp_digest_start(&hash);btp_digest_add(&hash,bytes,size);btp_digest_finish(&hash,actual);
    if (memcmp(actual,expected,32)) goto done;
    for (size_t i=12;i<size;) {
        if (size-i<8) goto done;
        const uint8_t *chunk=bytes+i;
        size_t n=dword(chunk+4),payload=i+8;
        if (n>size-payload || (n&1u)>size-payload-n) goto done;
        if (!memcmp(chunk,"fmt ",4)) {
            const uint8_t *p=bytes+payload;
            if (fmt || n<16 || word(p)!=1 || word(p+2)!=1 || dword(p+4)!=24000 ||
                dword(p+8)!=48000 || word(p+12)!=2 || word(p+14)!=16) goto done;
            fmt=1;
        } else if (!memcmp(chunk,"data",4)) {
            if (start || !n || (n&1u)) goto done;
            start=payload;samples=n/2;
        }
        i=payload+n+(n&1u);
    }
    if (!fmt || !samples) goto done;
    memmove(bytes,bytes+start,2*samples);
    cue->pcm=bytes;cue->frames=samples;valid=1;
done:
    if (!valid) free(bytes);
    return valid;
}

int btp_title_audio_load(BtpProject *p,BtpJson *j,unsigned binding,const char *root,
                         BtpDigest *digest,BtpError *error)
{
    char event[64],file[32],hex[65],path[4096];
    if (!btp_json_string(j,btp_json_field(j,binding,"event"),event,sizeof event) ||
        !btp_json_string(j,btp_json_field(j,binding,"file"),file,sizeof file) ||
        !btp_json_string(j,btp_json_field(j,binding,"sha256"),hex,sizeof hex) ||
        !btp_json_done(j,binding)) return 0;
    if (strcmp(file,"title.wav") || strlen(hex)!=64)
        return btp_json_error(j,binding,"expected title.wav and a lowercase SHA-256 digest");
    unsigned node=0;
    while (node<p->adventure.node_count && strcmp(event,p->adventure.nodes[node].id)) ++node;
    if (node==p->adventure.node_count || p->adventure.nodes[node].op!=BTP_EVENT_PICTURE)
        return btp_json_error(j,binding,"title audio requires an authored picture event");
    uint8_t expected[32]={0};
    for (unsigned i=0;i<64;++i) {
        const char *digits="0123456789abcdef",*at=strchr(digits,hex[i]);
        if (!at) return btp_json_error(j,binding,"invalid title audio digest");
        expected[i/2]=(uint8_t)(expected[i/2]*16+(at-digits));
    }
    /* The declared digest keeps silent installations compatible with the
       same project's saves. Only a confined, matching regular file plays. */
    btp_digest_add(digest,expected,sizeof expected);
    p->title_audio.node=node;
    BtpError optional;
    if (!btp_project_path(root,file,path,&optional)) return 1;
    FILE *f=btp_fopen(path,"rb");
    int ok=f && read_wave(f,&p->title_audio,expected);
    if (f) fclose(f);
    if (!ok) snprintf(error->text,sizeof error->text,"title.wav: invalid 24 kHz mono PCM or digest mismatch");
    return ok;
}

static int sample(const uint8_t *p)
{
    int value=(int)word(p);
    return value>=32768 ? value-65536 : value;
}

size_t btp_title_audio_render(const BtpTitleAudio *cue,size_t offset,int volume,
                              int16_t *out,size_t count)
{
    size_t end=2*cue->frames;
    for (size_t i=0;i<count;++i) {
        int value=0;
        if (offset<end) {
            const uint8_t *p=cue->pcm+(offset/2)*2;
            value=sample(p);
            if ((offset&1u) && offset+1<end) value=(value+sample(p+2))/2;
            ++offset;
        }
        out[i]=(int16_t)(value*volume/100);
    }
    return offset;
}
