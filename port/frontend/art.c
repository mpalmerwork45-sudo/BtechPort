#include "core/living_world.h"
#include "frontend/art.h"
#include "data/project.h"
#include "core/events.h"
#include "core/art_actions.h"
#include "core/effects.h"
#include "core/world.h"
#include "core/menu.h"
#include "frontend/pixels.h"

const BtpSceneEntrance *btp_art_next_door(const BtpAdventure *a,const BtpScene *scene,
    BtpDoorCursor *cursor,int *x,int *y)
{
    /* Even the widest icon and viewport together span less than a sector
       radius. Scan in world order to keep overlapping icons stable. */
    int adjacent=scene->world && a->version>=4;
    while (cursor->sector<(adjacent ? 9u : 1u)) {
        const BtpScene *m=scene;
        if (adjacent) {
            int col=(int)(cursor->sector%3)-1,row=(int)(cursor->sector/3)-1;
            int index=btp_adventure_world_at(a,scene->world,
                (int)scene->origin_x+64*col,(int)scene->origin_y+64*row);
            m=index<0 ? NULL : &a->maps[index];
        }
        if (m && cursor->door<m->entrance_count) {
            const BtpSceneEntrance *door=&m->entrances[cursor->door++];
            *x=door->x+2*((int)m->origin_x-(int)scene->origin_x);
            *y=door->y+2*((int)m->origin_y-(int)scene->origin_y);
            return door;
        }
        ++cursor->sector;cursor->door=0;
    }
    return NULL;
}
static uint32_t blend(uint32_t above,uint32_t below)
{
    unsigned alpha=above>>24;if (!alpha) return below;if (alpha==255) return above;
    uint32_t result=UINT32_C(0xff000000);
    for (unsigned shift=0;shift<24;shift+=8) {
        unsigned a=(above>>shift)&255u,b=(below>>shift)&255u;
        result|=((a*alpha+b*(255u-alpha)+127u)/255u)<<shift;
    }
    return result;
}
uint32_t btp_art_pixel(const BtpResources *r,unsigned id,unsigned frame,unsigned x,unsigned y,uint32_t below)
{
    if (!r->project || id>=r->project->graphics.count) return below;
    const BtpArt *a=&r->project->graphics;const BtpArtImage *im=&a->images[id];
    if (x>=im->width || y>=im->height) return below;
    return blend(a->pixels[im->frames[frame%im->count]+y*im->width+x],below);
}
int btp_art_draw(const BtpResources *r,unsigned id,unsigned frame,int x,int y,int left,int top,int right,int bottom,uint32_t f[BTP_PIXELS])
{
    if (!r->project || id>=r->project->graphics.count) return 0;
    const BtpArtImage *im=&r->project->graphics.images[id];
    for (unsigned yy=0;yy<im->height;++yy) for (unsigned xx=0;xx<im->width;++xx) {
        int px=x+(int)xx,py=y+(int)yy;
        if (px>=left && px<right && py>=top && py<bottom && px>=0 && px<320 && py>=0 && py<200)
            f[py*320+px]=btp_art_pixel(r,id,frame,xx,yy,f[py*320+px]);
    }
    return 1;
}
int btp_art_sprite(const BtpResources *r,unsigned slot,unsigned frame,int x,int y,int left,int top,int right,int bottom,uint32_t f[BTP_PIXELS])
{
    if (!r->project || slot>=BTP_ART_BINDINGS) return 0;
    return btp_art_draw(r,r->project->graphics.bindings[slot],frame,x,y,left,top,right,bottom,f);
}
int btp_art_unit(const BtpResources *r,const uint8_t m[125],unsigned frame,unsigned direction,
    int x,int y,int left,int top,int right,int bottom,uint32_t f[BTP_PIXELS])
{
    if (!r->project || (m[124]!=192 && m[124]!=193)) return 0;
    const BtpDefinitions *d=&r->project->definitions;if (m[123]>=d->mech_count) return 0;
    const BtpPresentationDefinition *p=&d->presentations[d->mechs[m[123]].presentation];
    if (p->graphic>=r->project->graphics.count) return 0;
    const BtpArtImage *im=&r->project->graphics.images[p->graphic];
    /* A 32-frame unit sheet is N,NE,E,SE,S,SW,W,NW, four frames each.
       Smaller sheets retain the original walk-index convention. */
    if (im->count==32) frame=(direction&7u)*4u+frame%4u;
    frame=btp_art_frame(&r->project->graphics,p->graphic,BTP_ANIM_WALK,direction,(frame%4u)*4u,frame);
    return btp_art_draw(r,p->graphic,frame,x+(24-(int)im->width)/2,y+24-(int)im->height,left,top,right,bottom,f);
}
int btp_art_person(const BtpResources *r,unsigned person,unsigned frame,unsigned direction,
    int x,int y,int left,int top,int right,int bottom,uint32_t f[BTP_PIXELS])
{
    unsigned im=btp_person_image(r,person);if (!r->project || im>=r->project->graphics.count) return 0;
    frame=btp_art_frame(&r->project->graphics,im,BTP_ANIM_WALK,direction,(frame%4u)*4u,frame);
    return btp_art_draw(r,im,frame,x,y,left,top,right,bottom,f);
}
int btp_art_actor(const BtpResources *r,const BtpState *s,unsigned actor,
    int x,int y,int left,int top,int right,int bottom,uint32_t f[BTP_PIXELS])
{
    unsigned im=btp_actor_image(r,s,actor);if (!r->project || im>=r->project->graphics.count) return 0;
    const BtpCombatUnit *u=&s->combat.unit[actor];unsigned elapsed,action=btp_actor_action(s,actor,&elapsed);
    const BtpArt *art=&r->project->graphics;
    if (!u->infantry && !btp_art_track(art,im,action)) return 0;
    if (u->record[0]==255 && action!=BTP_ANIM_DESTRUCTION && !btp_effects_pending_death(s,actor)) return 0;
    unsigned frame=btp_art_frame(art,im,action,u->direction,elapsed,s->combat.walk[actor]);
    if (!u->infantry) { x+=(24-(int)art->images[im].width)/2;y+=24-(int)art->images[im].height; }
    return btp_art_draw(r,im,frame,x,y,left,top,right,bottom,f);
}
int btp_art_picture(const BtpResources *r,const BtpState *s,uint32_t f[BTP_PIXELS])
{
    const BtpAdventure *a=btp_adventure(r);if (!a || s->event.phase!=BTP_EVENT_TEXT) return 0;
    const BtpEventNode *e=&a->nodes[s->event.node];if (e->op!=BTP_EVENT_PICTURE || e->picture==BTP_ART_NONE) return 0;
    const BtpArtImage *im=&r->project->graphics.images[e->picture];
    for (unsigned i=0;i<BTP_PIXELS;++i) f[i]=UINT32_C(0xff000000);
    int height=*e->text ? 128 : 200;
    return btp_art_draw(r,e->picture,s->tick/8u,(320-(int)im->width)/2,(height-(int)im->height)/2,0,0,320,height,f);
}
static void detailed_map(const BtpAdventure *a,const BtpScene *m,const BtpState *s,
                         const uint32_t *palette,uint32_t f[BTP_PIXELS])
{
    const BtpAuthoredWorld *world=&a->worlds[m->world-1];
    int menu=s->mode==BTP_ACTIONS && s->campaign.ui==BTP_MENU_MAP;
    int cx=menu ? s->menu.map_x : s->campaign.world_x;
    int cy=menu ? s->menu.map_y : s->campaign.world_y;
    int left=(btp_atlas_center(cx,(int)world->width,BTP_ATLAS_WIDTH)-BTP_ATLAS_WIDTH)/2;
    int top=(btp_atlas_center(cy,(int)world->height,BTP_ATLAS_HEIGHT)-BTP_ATLAS_HEIGHT)/2;
    /* Discovery still belongs to whole jigsaws. Resolve every visible
       tile so a one-tile road or door approach survives the reduction. */
    for (int y=0;y<BTP_ATLAS_HEIGHT;++y) for (int x=0;x<BTP_ATLAS_WIDTH;++x) {
        int tx=left+x,ty=top+y;
        const BtpSceneTile *tile=NULL;
        if (tx>=0 && ty>=0 && btp_world_seen(s,(unsigned)tx/8,(unsigned)ty/8))
            tile=btp_living_tile(a,s,m,tx-(int)m->origin_x,ty-(int)m->origin_y);
        f[(16+y)*320+x]=palette[tile ? tile->color : 0];
    }
    int px=s->campaign.world_x/2-left,py=s->campaign.world_y/2-top;
    if (px<0 || px>=BTP_ATLAS_WIDTH || py<0 || py>=BTP_ATLAS_HEIGHT) return;
    /* A contrasting outline keeps the player visible on pale ground. */
    for (int dy=-2;dy<=2;++dy) for (int dx=-2;dx<=2;++dx) {
        int x=px+dx,y=py+dy;
        if (x<0 || x>=BTP_ATLAS_WIDTH || y<0 || y>=BTP_ATLAS_HEIGHT) continue;
        if (dx*dx+dy*dy<=4) f[(16+y)*320+x]=palette[dx*dx+dy*dy<=1 ? 15 : 0];
    }
}
int btp_art_world_map(const BtpResources *r,const BtpState *s,uint32_t f[BTP_PIXELS])
{
    const BtpAdventure *a=btp_adventure(r);const BtpScene *m=btp_scene(r,s);
    if (!a || !m || !m->world) return 0;
    const BtpAuthoredWorld *world=&a->worlds[m->world-1];
    unsigned w=world->width/8,h=world->height/8,scale=280/w;
    if (scale>160/h) scale=160/h;
    if (scale>4) scale=4;
    int ox=(320-(int)(w*scale))/2,oy=(184-(int)(h*scale))/2;
    const uint32_t *palette=r->project->independent.loaded ? r->project->independent.palette : btp_palette;
    if (a->version>=4) { detailed_map(a,m,s,palette,f);return 1; }
    for (unsigned y=0;y<h;++y) for (unsigned x=0;x<w;++x) {
        const BtpSceneTile *t=btp_living_tile(a,s,m,(int)(8*x+4)-(int)m->origin_x,(int)(8*y+4)-(int)m->origin_y);
        uint32_t color=t && btp_world_seen(s,x,y) ? palette[t->color] : palette[0];
        for (unsigned yy=0;yy<scale;++yy) for (unsigned xx=0;xx<scale;++xx) f[(oy+(int)(y*scale+yy))*320+ox+(int)(x*scale+xx)]=color;
    }
    int px=ox+(int)(s->campaign.world_x/16u*scale),py=oy+(int)(s->campaign.world_y/16u*scale);
    for (int d=-2;d<=2;++d) {
        if (px+d>=0 && px+d<320 && py>=0 && py<200) f[py*320+px+d]=palette[15];
        if (py+d>=0 && py+d<200 && px>=0 && px<320) f[(py+d)*320+px]=palette[15];
    }
    return 1;
}
