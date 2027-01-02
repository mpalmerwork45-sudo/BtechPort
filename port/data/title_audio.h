#ifndef BTP_TITLE_AUDIO_H
#define BTP_TITLE_AUDIO_H
#include "data/json.h"
#include "data/resources.h"
#include "data/digest.h"
#include <stdint.h>

struct BtpProject;
typedef struct {
    unsigned node;
    uint8_t *pcm; /* Mono signed little-endian PCM at 24 kHz. */
    size_t frames;
} BtpTitleAudio;

int btp_title_audio_load(struct BtpProject *p,BtpJson *json,unsigned binding,
                         const char *root,BtpDigest *digest,BtpError *error);
/* Returns the next 48 kHz device position. At EOF the remaining samples
   stay silent, so holding the painting never repeats the cue. */
size_t btp_title_audio_render(const BtpTitleAudio *cue,size_t offset,int volume,
                              int16_t *out,size_t count);
#endif
