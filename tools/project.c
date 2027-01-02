#include "data/project.h"
#include "data/chi.h"
#include "data/content.h"
#include "data/portraits.h"
#include "data/file.h"
#include "frontend/pixels.h"
#include "data/sprites.h"
#include "data/unit_data.h"
#include "data/art.h"
#include "core/animation.h"
#include "core/commands.h"
#include "core/mission_state.h"
#include "core/living_world.h"
#include "chi_resources.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <direct.h>
#include <fcntl.h>
#include <io.h>
#define make_directory(p) btp_file_mkdir(p)
#else
#include <sys/stat.h>
#define make_directory(p) mkdir(p,0700)
#endif

static int capabilities(void)
{
    /* Query the compiled adapter's constants. Authoring clients must not
       advertise expanded limits merely because a schema accepts them. */
    printf("{\"format\":\"btp-runtime-capabilities-v1\",\"runtime_version\":\"%s\","
        "\"formats\":[\"" BTP_GAMEPLAY_FORMAT "\",\"btp-chi-bridge-v1\",\"btp-chi-missions-v1\",\"btp-chi-services-v1\",\"btp-chi-scripts-v1\",\"btp-chi-campaign-v1\",\"btp-chi-spatial-v1\",\"btp-chi-presentation-v1\",\"btp-project-v1\",\"btp-content-v1\",\"btp-adventure-v1\",\"btp-adventure-v2\",\"btp-adventure-v3\",\"btp-adventure-v4\",\"btp-adventure-v5\",\"btp-adventure-v6\",\"btp-art-v1\",\"btp-presentation-v1\"],"
        "\"limits\":{\"maps\":%u,\"events\":%u,\"flags\":%u,\"tiles\":%u,\"jigsaws\":%u,\"worlds\":%u,"
        "\"people\":%u,\"shops\":%u,\"encounters\":%u,\"objectives\":%u,\"definitions_per_collection\":%u,"
        "\"images\":%u,\"frames_per_image\":%u,\"art_pixels\":%u,\"animation_tracks\":%u,"
        "\"world_sectors_total\":%u,\"discovery_cells\":%u,\"map_min_side\":16,\"map_width\":64,\"map_height\":64,\"entrances_per_map\":%u,"
        "\"overlays_per_map\":32,\"enemies_per_encounter\":12,\"choice_options\":%u,"
        "\"variables\":%u,\"regions\":%u,\"conditions_per_check\":%u,\"counter_maximum\":%u,\"combat_groups\":%u,\"combat_hooks\":%u,\"actor_waypoints\":%u},"
        "\"format_limits\":{"
        "\"btp-adventure-v1\":{\"people\":16,\"shops\":16,\"maps\":16,\"events\":256,\"combat_groups\":16,\"combat_hooks\":32,\"encounters\":16,\"objectives\":32,\"variables\":32,\"tiles\":64,\"world_sectors_total\":%u,\"discovery_cells\":%u},"
        "\"btp-adventure-v2\":{\"people\":16,\"shops\":16,\"maps\":16,\"events\":256,\"combat_groups\":16,\"combat_hooks\":32,\"encounters\":16,\"objectives\":32,\"variables\":32,\"world_sectors_total\":%u,\"discovery_cells\":%u},"
        "\"btp-adventure-v3\":{\"people\":16,\"shops\":16,\"events\":1024,\"combat_groups\":16,\"combat_hooks\":32,\"world_sectors_total\":%u,\"discovery_cells\":%u},"
        "\"btp-adventure-v4\":{\"people\":16,\"shops\":16,\"events\":1024,\"combat_groups\":16,\"combat_hooks\":32,\"tactical_units\":32},"
        "\"btp-adventure-v5\":{\"events\":1024,\"combat_groups\":16,\"combat_hooks\":32,\"tactical_units\":32},"
        "\"btp-adventure-v6\":{\"events\":2048,\"combat_groups\":64,\"combat_hooks\":128,\"tactical_units\":64}},"
        "\"format_requirements\":{\"btp-adventure-v3\":{\"minimum_runtime\":\"0.2.0\",\"save_version\":52,\"upgrade_operation\":\"campaign.upgrade\"},"
        "\"btp-adventure-v4\":{\"minimum_runtime\":\"0.4.0\",\"save_version\":%u,\"upgrade_operation\":\"campaign.upgrade\",\"version\":4},"
        "\"btp-adventure-v5\":{\"minimum_runtime\":\"0.7.0\",\"save_version\":%u,\"upgrade_operation\":\"campaign.upgrade\",\"version\":5},"
        "\"btp-adventure-v6\":{\"minimum_runtime\":\"0.8.0\",\"save_version\":%u,\"upgrade_operation\":\"campaign.upgrade\",\"version\":6}},"
        "\"memory_bytes\":{\"adventure\":%zu,\"project\":%zu,\"scene\":%zu,\"resources\":%zu,\"state\":%zu,"
        "\"save_payload\":%u,\"large_world_payload\":%u,\"extended_campaign_payload\":%u},"
        "\"living_world\":{\"minimum_runtime\":\"0.5.0\",\"save_version\":%u,\"terrain_changes\":%u,\"world_actors\":%u,"
        "\"stops\":%u,\"travel_links\":%u,\"world_events\":%u,\"max_minute\":%u,\"payload_bytes\":%u},"
        "\"campaign_progress\":{\"minimum_runtime\":\"0.6.0\",\"save_version\":%u,\"contracts\":%u,"
        "\"tactical_units\":%u,\"max_repair_rounds\":%u,\"max_contract_amount\":%u,\"payload_bytes\":%u},"
        "\"event_ops\":[\"end\",\"say\",\"choice\",\"if\",\"flag\",\"reward\",\"recruit\",\"transfer\",\"shop\",\"battle\",\"lua\",\"finish\",\"picture\",\"repair\",\"rearm\",\"heal\",\"salvage\",\"variable\",\"objective\",\"check\",\"reinforce\",\"battle_end\",\"terrain\",\"actor\",\"travel\",\"wait\",\"contract\",\"pay_debt\",\"tactical_unit\",\"loan_strain\",\"hangar\",\"owned_service\",\"load_game\",\"supply\"],"
        "\"lua_api\":[\"game.flag\",\"game.credits\",\"game.command\",\"game.variable\",\"game.objective\",\"game.in_region\",\"game.combat_round\",\"game.group_count\",\"game.party_skill\",\"game.has_kit\",\"game.minutes\",\"game.changed\",\"game.actor\",\"game.stock\",\"game.contract\",\"game.account\",\"game.tactical_unit\"],"
        "\"gameplay\":{\"format\":\"" BTP_GAMEPLAY_FORMAT "\",\"minimum_runtime\":\"0.3.0\","
        "\"profiles\":[\"chi:legacy-v1\",\"chi:updated-lrm-v1\"],\"movement_steps\":[1,2,4],"
        "\"party_queries\":[\"credits\",\"party_skill\",\"has_kit\"],\"kits\":[\"medical\",\"surgery\"],"
        "\"skills\":[\"%s\",\"%s\",\"%s\",\"%s\",\"%s\",\"%s\",\"%s\"]},"
        "\"coordinate_spaces\":{\"map_tile\":\"16 pixels; local origin; rows and overlays\","
        "\"movement\":\"8 pixels; local origin; entrances, start, enemies and transfers\","
        "\"world_tile\":\"16 pixels; planet origin; city origins and patches\","
        "\"jigsaw\":\"8 by 8 map tiles; world pieces grid\"},\"logical_tick_ms\":32}\n",
        BTP_RUNTIME_VERSION,BTP_LOCAL_SCENES,BTP_EVENT_NODES,BTP_EVENT_FLAGS,BTP_SCENE_TILES,BTP_JIGSAWS,BTP_WORLDS,
        BTP_SCENE_PEOPLE,BTP_SCENE_SHOPS,BTP_SCENE_BATTLES,BTP_OBJECTIVES,BTP_DEFINITION_LIMIT,
        BTP_ART_IMAGES,BTP_ART_FRAMES,BTP_ART_PIXELS,BTP_ART_TRACKS,BTP_SCENES-BTP_LOCAL_SCENES,
        BTP_LARGE_DISCOVERY,BTP_SCENE_ENTRANCES,BTP_EVENT_OPTIONS-1,
        BTP_VARIABLES,BTP_REGIONS,BTP_CONDITIONS,BTP_COUNTER_MAX,BTP_COMBAT_GROUPS,BTP_COMBAT_HOOKS,BTP_ACTOR_WAYPOINTS,
        BTP_WORLD_SECTORS,BTP_AUTHORED_DISCOVERY,BTP_WORLD_SECTORS,BTP_AUTHORED_DISCOVERY,
        BTP_WORLD_SECTORS,BTP_AUTHORED_DISCOVERY,BTP_LARGE_WORLD_SAVE_VERSION,BTP_LARGE_WORLD_SAVE_VERSION,BTP_EXTENDED_SAVE_VERSION,
        sizeof(BtpAdventure),sizeof(BtpProject),sizeof(BtpScene),sizeof(BtpResources),sizeof(BtpState),
        BTP_STATE_BYTES,BTP_LARGE_STATE_BYTES,(unsigned)BTP_EXTENDED_STATE_BYTES,
        BTP_LIVING_SAVE_VERSION,BTP_TERRAIN_CHANGES,BTP_WORLD_ACTORS,BTP_WORLD_STOPS,BTP_TRAVEL_LINKS,
        BTP_WORLD_EVENTS,BTP_TIME_LIMIT,BTP_LIVING_STATE_BYTES,
        BTP_PROGRESS_SAVE_VERSION,BTP_CONTRACTS,BTP_V5_TACTICAL_UNITS,BTP_REPAIR_ROUNDS,BTP_CONTRACT_AMOUNT,BTP_PROGRESS_STATE_BYTES,
        btp_skill_names[0],btp_skill_names[1],btp_skill_names[2],btp_skill_names[3],btp_skill_names[4],btp_skill_names[5],btp_skill_names[6]);
    return ferror(stdout) ? 1 : 0;
}

/* Report the compiled package. Editable definitions alone cannot distinguish
   imported CHI from an authored campaign using the same terrain and units. */
static void describe_profile(const BtpProject *p)
{
    const BtpGameplay *g=&p->gameplay;
    const char *campaign=p->chi_edition==1 ? "imported-original" : p->chi_edition==2 ? "imported-updated" :
        p->independent.loaded ? "independent" : p->adventure.loaded ? "authored-chi" : "chi-training";
    int native=p->chi_edition || !p->adventure.loaded;
    int broker=native && (g->features&BTP_FEATURE_BROKER) &&
        (!p->chi_spatial || !p->chi_spatial->broker_configured || p->chi_spatial->broker_enabled);
    printf("{\"format\":\"" BTP_GAMEPLAY_FORMAT "\",\"campaign\":\"%s\",\"configured\":%u,"
        "\"rules_profile\":\"%s\",\"combat_default\":\"%s\",\"allow_combat_change\":%u,"
        "\"movement_steps\":%u,\"combat_speed\":%u,\"outtakes\":%u,"
        "\"native_broker\":%d,\"authored_shops\":%u,\"native_bld\":%d,\"bridge\":%d,"
        "\"event_graph\":%u,\"lua_scripts\":%u,\"worlds\":%u,\"presentation\":\"%s\","
        "\"save_policy\":\"strict-content-v1\",\"save_envelope\":\"BTG1\",\"digest\":\"",
        campaign,g->configured,p->definitions.rules.fingerprint ? "chi:updated-lrm-v1" : "chi:legacy-v1",
        g->enhanced ? "enhanced" : "legacy",g->allow_change,g->steps,g->speed,g->outtakes,
        broker,p->adventure.shop_count,native,p->chi_bridge!=NULL,p->adventure.version,p->script_count,
        native ? 1u : p->adventure.world_count,p->independent.loaded ? "independent" : "chi");
    for (unsigned i=0;i<32;++i) printf("%02x",p->digest[i]);
    puts("\"}");
}

/* Read the same composed cells used by movement and rendering. A bounded
   crop keeps the editor preview independent of the total world size. */
static int preview_world(const char *directory,const char *identity,unsigned x,unsigned y,unsigned width,unsigned height)
{
    BtpError error={0};
    BtpRoster *roster=calloc(1,sizeof *roster);
    BtpPortraits *portraits=calloc(1,sizeof *portraits);
    BtpProject *project=NULL;
    int ok=0;
    if (roster && portraits) project=btp_project_load(directory,roster,portraits,&error);
    free(roster);
    free(portraits);
    if (!project) {
        fprintf(stderr,"%s\n",error.text[0] ? error.text : "Cannot allocate world preview");
        return 0;
    }
    const BtpAdventure *a=&project->adventure;
    unsigned i=0;
    while (i<a->world_count && strcmp(identity,a->worlds[i].id)) ++i;
    if (i==a->world_count || x+width>a->worlds[i].width || y+height>a->worlds[i].height) {
        fputs("Select an in-bounds crop of an authored world\n",stderr);
        goto done;
    }
    /* Preview minute zero before start events, so timetable occupants use
       the same tile selection as gameplay without running arbitrary events. */
    BtpState initial={0};btp_mission_initialize(&initial,a);
    const BtpScene *first=&a->maps[a->worlds[i].base];
    printf("{\"world\":\"%s\",\"at\":[%u,%u],\"rows\":[",identity,x,y);
    for (unsigned dy=0;dy<height;++dy) {
        fputs(dy ? ",[" : "[",stdout);
        for (unsigned dx=0;dx<width;++dx) {
            const BtpSceneTile *tile=btp_living_tile(a,&initial,first,(int)(x+dx),(int)(y+dy));
            printf("%s\"%s\"",dx ? "," : "",tile->id);
        }
        putchar(']');
    }
    fputs("],\"entrances\":[",stdout);
    unsigned entries=0;
    for (unsigned m=0;m<a->local_count;++m) {
        const BtpScene *town=&a->maps[m];
        if (town->world!=i+1) continue;
        for (unsigned d=0;d<town->entrance_count;++d) {
            const BtpSceneEntrance *door=&town->entrances[d];
            unsigned ex=2*town->origin_x+door->x,ey=2*town->origin_y+door->y;
            if (ex<2*x || ex>=2*(x+width) || ey<2*y || ey>=2*(y+height)) continue;
            printf("%s{\"id\":\"%s\",\"map\":\"%s\",\"at\":[%u,%u]}",entries++ ? "," : "",door->id,town->id,ex,ey);
        }
    }
    if (a->living) fputs("],\"minute\":0}\n",stdout);
    else puts("]}");
    ok=!ferror(stdout);
done:
    btp_project_free(project);
    return ok;
}

static BtpResources *preview_resources(const char *directory,int project,BtpContent *content,BtpError *error)
{
    if (project) return btp_content_load_project(content,directory,NULL,error) ? content->resources : NULL;
    content->resources=calloc(1,sizeof *content->resources);
    return content->resources && btp_resources_load(directory,content->resources,error) ? content->resources : NULL;
}
static int terrain_animations(const char *directory,int project)
{
    BtpError error={0};BtpContent content={0};BtpResources *r=preview_resources(directory,project,&content,&error);
    uint32_t *atlas=malloc(BTP_TILE_ATLAS_PIXELS*sizeof *atlas);
    int ok=r && atlas && btp_map_tile_atlas(&r->terrain_animation,atlas);
    if (!ok) {
        fprintf(stderr,"Cannot preview terrain animation: %s\n",error.text[0] ? error.text : "missing animation sheet or allocation failed");
        free(atlas);btp_content_close(&content);return 0;
    }
    /* Export only on request, to memory: mappings and colors come from the
       game's decoder/rules, rather than a second editor implementation. */
    fputs("{\"frame_ticks\":4,\"tiles\":[",stdout);unsigned count=0;
    for (unsigned tile=0;tile<250;++tile) {
        if (!btp_terrain_frame(tile,0)) continue;
        printf("%s{\"graphic\":%u,\"frames\":[",count++ ? "," : "",tile);
        for (unsigned phase=0;phase<3;++phase) {
            unsigned frame=btp_terrain_frame(tile,phase);
            fputs(phase ? ",[" : "[",stdout);
            for (unsigned y=0;y<16;++y) {
                fputs(y ? ",\"" : "\"",stdout);
                for (unsigned x=0;x<16;++x) {
                    unsigned at=((frame/16)*16+y)*BTP_TILE_ATLAS_SIDE+(frame%16)*16+x;
                    printf("%06xff",atlas[at]&0xffffffu);
                }
                putchar('"');
            }
            putchar(']');
        }
        fputs("]}",stdout);
    }
    puts("]}");free(atlas);btp_content_close(&content);return !ferror(stdout);
}

static int preview_tiles(const char *directory,const char *name,int project)
{
    BtpError error={0};
    if (strcmp(name,"chi:land") && strcmp(name,"chi:destroyed") && strcmp(name,"chi:cache") && strcmp(name,"chi:maproom")) {
        fprintf(stderr,"Unknown tile sheet: %.180s\n",name);return 0;
    }
    /* The original resource set is large enough to exceed Windows' default
       stack. This read-only preview shares the validated game loader. */
    BtpContent content={0};BtpResources *resources=preview_resources(directory,project,&content,&error);
    uint32_t *atlas=malloc(BTP_TILE_ATLAS_PIXELS*sizeof *atlas);
    int ok=resources && atlas;
    if (!ok && !error.text[0]) snprintf(error.text,sizeof error.text,"Tile preview allocation failed");
    if (ok) {
        const BtpGraphic *sheet=!strcmp(name,"chi:land") ? &resources->tiles : !strcmp(name,"chi:destroyed") ? &resources->destroyed_tiles :
            !strcmp(name,"chi:cache") ? &resources->cache_tiles : &resources->maproom_tiles;
        ok=btp_map_tile_atlas(sheet,atlas);
        if (!ok) snprintf(error.text,sizeof error.text,"Tile preview requires a format-1 map tile sheet");
    }
#ifdef _WIN32
    /* Tk consumes P6 bytes from a pipe; text mode would corrupt LF pixels. */
    if (ok && _setmode(_fileno(stdout),_O_BINARY)==-1) {
        ok=0;snprintf(error.text,sizeof error.text,"Cannot set binary tile preview output");
    }
#endif
    if (ok) {
        ok=fprintf(stdout,"P6\n%d %d\n255\n",BTP_TILE_ATLAS_SIDE,BTP_TILE_ATLAS_SIDE)>0;
        unsigned char row[BTP_TILE_ATLAS_SIDE*3];
        for (unsigned y=0;y<BTP_TILE_ATLAS_SIDE && ok;++y) {
            for (unsigned x=0;x<BTP_TILE_ATLAS_SIDE;++x) {
                uint32_t color=atlas[y*BTP_TILE_ATLAS_SIDE+x];
                row[x*3]=(unsigned char)(color>>16);
                row[x*3+1]=(unsigned char)(color>>8);
                row[x*3+2]=(unsigned char)color;
            }
            ok=fwrite(row,1,sizeof row,stdout)==sizeof row;
        }
        if (fflush(stdout)) ok=0;
        if (!ok) snprintf(error.text,sizeof error.text,"Cannot write tile preview output");
    }
    if (!ok) fprintf(stderr,"%s\n",error.text);
    free(atlas);btp_content_close(&content);return ok;
}
static int source_sprite(const char *directory,unsigned first,unsigned count)
{
    if (!count || count>32 || first>=BTP_SPRITE_COUNT || count>BTP_SPRITE_COUNT-first) return 0;
    BtpResources *r=calloc(1,sizeof *r);BtpError error={0};BtpSpriteRect rect;
    if (!r || !btp_resources_load(directory,r,&error) || !btp_sprite_rect(first,&rect)) { fprintf(stderr,"%s\n",error.text);free(r);return 0; }
    for (unsigned i=0;i<count;++i) {
        BtpSpriteRect next;btp_sprite_rect(first+i,&next);
        if (next.width!=rect.width || next.height!=rect.height) { fputs("Choose frames with equal dimensions.\n",stderr);free(r);return 0; }
    }
    printf("{\"id\":\"chi:sprite-%u\",\"name\":\"Original sprite %u\",\"kind\":\"sprite\",\"width\":%u,\"height\":%u,\"frames\":[",first,first,rect.width,rect.height);
    const unsigned palette[]={0,0,2,3,4,9,6,7,8,1,10,11,12,13,14,15};
    for (unsigned i=0;i<count;++i) {
        btp_sprite_rect(first+i,&rect);printf("%s[",i ? "," : "");
        for (unsigned y=0;y<rect.height;++y) {
            printf("%s\"",y ? "," : "");
            for (unsigned x=0;x<rect.width;++x) {
                unsigned color=r->sprites.pixels[(rect.y+y)*320+rect.x+x]&15u;
                printf("%06x%02x",btp_palette[palette[color]]&0xffffffu,color ? 255u : 0u);
            }
            putchar('"');
        }
        putchar(']');
    }
    puts("]}");free(r);return !ferror(stdout);
}

static int provenance(const char *roster,const char *directory,BtpError *error)
{
    /* Retain pack attribution separately from generated definitions. These
       documents do not participate in save compatibility or grant a license. */
    const char *source_names[]={"README.md","LICENSE.md","sources.json","art/README.md"};
    const char *target_names[]={"SOURCE-README.md","LICENSE.md","sources.json","ART-SOURCE-README.md"};
    size_t prefix=0;for (const char *p=roster;*p;++p) if (*p=='/' || *p=='\\') prefix=(size_t)(p-roster)+1;
    for (unsigned i=0;i<4;++i) {
        char source[4096],target[4096];
        int a=snprintf(source,sizeof source,"%.*s%s",(int)prefix,roster,source_names[i]);
        int b=snprintf(target,sizeof target,"%s/%s",directory,target_names[i]);
        if (a<0 || b<0 || (size_t)a>=sizeof source || (size_t)b>=sizeof target) return 0;
        FILE *in=btp_fopen(source,"rb");if (!in && errno==ENOENT) continue;
        FILE *out=in ? btp_file_create(target) : NULL;
        if (!in || !out) { if (in) fclose(in);snprintf(error->text,256,"Cannot copy attribution: %.180s",source);return 0; }
        unsigned char bytes[4096];size_t n;int ok=1;
        while ((n=fread(bytes,1,sizeof bytes,in))) if (fwrite(bytes,1,n,out)!=n) { ok=0;break; }
        if (ferror(in)) ok=0;
        if (fclose(in)) ok=0;
        if (fclose(out)) ok=0;
        if (!ok) { snprintf(error->text,256,"Cannot copy attribution: %.180s",source);return 0; }
    }
    return 1;
}

static int original_units(const char *output,const char *cache)
{
    /* Reuse the authored-definition exporter for local original templates.
       Only symbolic numeric blueprints leave the cache; no binary resources
       or sprites are copied. Library prices are an explicit authored estimate. */
    BtpCombatData *combat=calloc(1,sizeof *combat);BtpRoster *roster=calloc(1,sizeof *roster);
    BtpError error={0};BtpCombatProfile profile={0};int ok=combat && roster;
    if (ok) ok=btp_combat_data_load(cache,combat,&error);
    if (ok) {
        strcpy(roster->package,"chi-original");strcpy(roster->version,"1.0.0");
        const BtpMechTemplate kinds[]={BTP_MECH_LOAN,BTP_MECH_COMMANDO,BTP_MECH_JENNER,BTP_MECH_ENCOUNTER,BTP_MECH_ARENA,BTP_MECH_URBANMECH};
        const unsigned counts[]={3,1,1,3,11,1};
        for (unsigned group=0;group<6;++group) for (unsigned i=0;i<counts[group];++i) {
            const uint8_t *m=btp_mech_template(combat,kinds[group],i);unsigned weapons=0;
            for (unsigned at=51;at<86;++at) weapons+=(m[at]&127u)>=16 && (m[at]&127u)<=32;
            if (!weapons || weapons>10 || m[16]<20 || m[16]>100 || !m[49]) continue;
            unsigned found=0;while(found<roster->count && memcmp(roster->mechs[found].record,m,15))++found;
            if(found<roster->count)continue;
            BtpRosterMech *unit=&roster->mechs[roster->count++];memcpy(unit->record,m,125);
            snprintf(unit->id,sizeof unit->id,"chi-original:template-%u",roster->count);
            unit->price=(uint32_t)m[16]*350u;
            unit->record[124]=(uint8_t)(btp_mech_record_sprite(m,0)==146 ? 193 : 192);
            /* Template damage/actor flags are instance state. Export intact
               capacities, keeping armament, gait and heat-sink definitions. */
            for(unsigned at=17;at<36;++at)if(unit->record[at+69]>unit->record[at])unit->record[at]=unit->record[at+69];
            /* The training Chameleon has dummy structure, including zero
               limbs. Use the minimum compatible with its armour for this
               authored adaptation, documented with the library entry. */
            for(unsigned part=0;part<8;++part) {
                unsigned armor=unit->record[17+part];
                if(part==1)armor+=unit->record[25];
                if(part==4)armor+=unit->record[26];
                if(part==6)armor+=unit->record[27];
                if(part==3 && armor>=3)armor-=3;
                unsigned minimum=(armor+1u)/2u;if(!minimum)minimum=1;
                if(unit->record[28+part]<minimum)unit->record[28+part]=(uint8_t)minimum;
            }
            for(unsigned at=36;at<38;++at)unit->record[at]=m[at+69];
            for(unsigned at=51,bin=0;at<86;++at) {
                unsigned type=m[at]&127u;unit->record[at]=(uint8_t)type;
                if(type>=16 && type<=32) {
                    unsigned consuming=(type>=20 && type<=24) || type>=26;
                    unit->ammo_cost[bin]=(uint8_t)(consuming ? 3u : 0u);
                    unit->record[39+bin]=(uint8_t)(consuming ? (m[107+bin] && m[107+bin]!=255 ? m[107+bin] : 20u) : 255u);
                    ++bin;
                }
            }
        }
        ok=roster->count && btp_definitions_export(output,roster,combat,&profile,error.text);
    }
    if(!ok)fprintf(stderr,"%s\n",error.text);
    free(combat);free(roster);return ok;
}

static int chi_program(const char *directory,const char *identity)
{
    BtpContent content={0};BtpError error={0};int ok=0;
    if (!btp_content_load_project(&content,directory,NULL,&error)) goto done;
    BtpProject *project=(BtpProject *)content.resources->project;
    if (!project->chi_scripts) { snprintf(error.text,sizeof error.text,"Enable BLD sources with Project > CHI scripts first");goto done; }
    unsigned slot=0;while (slot<26 && strcmp(project->chi_scripts->programs[slot].id,identity)) ++slot;
    if (slot==26) { snprintf(error.text,sizeof error.text,"Unknown BLD program ID");goto done; }
    const BtpChiProgram *p=&project->chi_scripts->programs[slot];const BtpBld *b=&content.resources->buildings[slot];
    printf("{\"format\":\"btp-chi-compiled-program-v1\",\"id\":\"%s\",\"resource\":\"%s\",\"length\":%u,\"encrypted\":\"%02x%02x",
        p->id,btp_chi_resource_name(27+slot),b->length,b->length&255u,b->length>>8);
    for (unsigned i=0;i<b->length;++i) printf("%02x",((b->bytes[i]^233u)-41u)&255u);
    fputs("\",\"nodes\":[",stdout);
    for (unsigned i=0;i<p->count;++i) {
        const BtpChiInstruction *n=&p->nodes[i];
        printf("%s{\"id\":\"%s\",\"offset\":%u,\"length\":%u,\"original_size\":%u,\"origin\":",i ? "," : "",n->id,n->offset,n->length,n->original_size);
        if (n->origin==UINT16_MAX) fputs("null",stdout);else printf("%u",n->origin);
        printf(",\"opcode\":%u,\"field_path\":\"$.programs[%s].nodes[%s]\"}",n->opcode,p->id,n->id);
    }
    puts("]}");ok=!ferror(stdout);
done:if (!ok) fprintf(stderr,"%s\n",error.text);btp_content_close(&content);return ok ? 0 : 1;
}
int main(int argc,char **argv)
{
    if (argc==3 && (!strcmp(argv[1],"chi-services") || !strcmp(argv[1],"chi-missions"))) {
        BtpContent c={0};BtpError e={0};
        if (!btp_content_load_project(&c,argv[2],NULL,&e)) { fprintf(stderr,"%s\n",e.text);return 1; }
        if (!c.resources->project->chi_edition) { fputs("Native services require an imported CHI campaign\n",stderr);btp_content_close(&c);return 1; }
        if (!strcmp(argv[1],"chi-missions")) btp_chi_missions_catalogue(c.resources);else btp_chi_services_catalogue(c.resources);btp_content_close(&c);return ferror(stdout) ? 1 : 0;
    }
    if (argc==4 && !strcmp(argv[1],"chi-program")) return chi_program(argv[2],argv[3]);
    if (argc>=2 && !strcmp(argv[1],"chi-resource")) return btp_tool_chi_resource(argc,argv);
    if (argc>=2 && !strcmp(argv[1],"chi-world")) return btp_tool_chi_world(argc,argv);
    if (argc>=2 && !strcmp(argv[1],"chi-grid")) return btp_tool_chi_grid(argc,argv);
    if (argc>=2 && !strcmp(argv[1],"chi-world-editor")) return btp_tool_chi_world_editor(argc,argv);
    if (argc==2 && !strcmp(argv[1],"capabilities")) return capabilities();
    if (argc==4 && !strcmp(argv[1],"formation") && !strcmp(argv[2],"--combat-data")) {
        BtpCombatData *c=calloc(1,sizeof *c);BtpError error={0};int ok=c && btp_combat_data_load(argv[3],c,&error);
        if (ok) {
            fputs("{\"people\":[",stdout);
            for (unsigned i=0;i<8;++i) printf("%s[%d,%d]",i ? "," : "",c->formation_x[i],c->formation_y[i]);
            fputs("],\"mechs\":[",stdout);
            for (unsigned i=0;i<4;++i) printf("%s[%d,%d]",i ? "," : "",c->mech_formation_x[i],c->mech_formation_y[i]);
            puts("]}");
        } else fprintf(stderr,"%s\n",c ? error.text : "Cannot allocate formation data");
        free(c);return ok ? 0 : 1;
    }
    if(argc==5 && !strcmp(argv[1],"export-original-units") && !strcmp(argv[3],"--combat-data"))
        return original_units(argv[2],argv[4]) ? 0 : 1;
    if (argc>=2 && !strcmp(argv[1],"source-sprite")) {
        if ((argc!=6 && argc!=8) || strcmp(argv[2],"--data") || strcmp(argv[4],"--sprite") || (argc==8 && strcmp(argv[6],"--frames"))) {
            fputs("Usage: btp-project source-sprite --data DIRECTORY --sprite 0..375 [--frames 1..32]\n",stderr);return 2;
        }
        char *end;unsigned long first=strtoul(argv[5],&end,10);if (!*argv[5] || *end || first>=BTP_SPRITE_COUNT) return 2;
        unsigned long count=1;
        if (argc==8) { count=strtoul(argv[7],&end,10);if (!*argv[7] || *end || !count || count>32) return 2; }
        return source_sprite(argv[3],(unsigned)first,(unsigned)count) ? 0 : 1;
    }
    if (argc>=2 && !strcmp(argv[1],"preview-world")) {
        unsigned box[4];
        if (argc!=8) goto world_usage;
        for (unsigned i=0;i<4;++i) {
            char *end;
            unsigned long value=strtoul(argv[i+4],&end,10);
            if (!*argv[i+4] || *end || value>(i<2 ? 1023u : 64u) || (i>=2 && !value)) goto world_usage;
            box[i]=(unsigned)value;
        }
        return preview_world(argv[2],argv[3],box[0],box[1],box[2],box[3]) ? 0 : 1;
world_usage:
        fputs("Usage: btp-project preview-world DIRECTORY WORLD X Y WIDTH HEIGHT (up to 64x64 tiles)\n",stderr);
        return 2;
    }
    if (argc>=2 && !strcmp(argv[1],"preview-tiles")) {
        if (argc!=6 || (strcmp(argv[2],"--data") && strcmp(argv[2],"--project")) || strcmp(argv[4],"--sheet")) {
            fputs("Usage: btp-project preview-tiles --data DIRECTORY --sheet chi:land|chi:destroyed\n",stderr);return 2;
        }
        return preview_tiles(argv[3],argv[5],!strcmp(argv[2],"--project")) ? 0 : 1;
    }
    if (argc==4 && !strcmp(argv[1],"terrain-animations") && (!strcmp(argv[2],"--data") || !strcmp(argv[2],"--project")))
        return terrain_animations(argv[3],!strcmp(argv[2],"--project")) ? 0 : 1;
    if (argc<3) {
        fputs("Usage:\n  btp-project validate DIRECTORY\n  btp-project profile DIRECTORY\n  btp-project validate-content FILE\n"
            "  btp-project preview-world DIRECTORY WORLD X Y WIDTH HEIGHT\n"
            "  btp-project export NEW_DIRECTORY --roster FILE --combat-data FILE\n"
            "  btp-project export-original-units NEW_FILE --combat-data FILE\n"
            "  btp-project preview-tiles --data DIRECTORY --sheet chi:land|chi:destroyed\n"
            "  btp-project terrain-animations --data DIRECTORY\n"
            "Export reads adjacent combat.json and art, writing explicit references.\n",stderr);return 2;
    }
    BtpError error={0};int ok=0;
    BtpRoster *r=calloc(1,sizeof *r);BtpPortraits *art=calloc(1,sizeof *art);BtpDefinitions *d=calloc(1,sizeof *d);
    if (!r || !art || !d) { free(r);free(art);free(d);return 1; }
    if (!strcmp(argv[1],"profile") && argc==3) {
        BtpProject *p=btp_project_load(argv[2],r,art,&error);
        if (p) { describe_profile(p);btp_project_free(p);ok=!ferror(stdout); }
    } else if (!strcmp(argv[1],"validate") && argc==3) {
        BtpProject *p=btp_project_load(argv[2],r,art,&error);
        if (p) {
            printf("Valid project %s %s: %u mechs, %u weapons",p->id,p->version,r->count,p->definitions.weapon_count);
            if (p->adventure.loaded) printf("; %u maps, %u event nodes",p->adventure.map_count,p->adventure.node_count);
            fputs("; SHA-256 ",stdout);
            for (unsigned i=0;i<32;++i) printf("%02x",p->digest[i]);
            puts("");btp_project_free(p);ok=1;
        }
    } else if (!strcmp(argv[1],"validate-content") && argc==3) {
        ok=btp_definitions_load(argv[2],d,error.text) && btp_definitions_compile(d,r,error.text);
        if (ok) printf("Valid content %s %s: %u mechs, %u weapons\n",d->id,d->version,d->mech_count,d->weapon_count);
    } else if (!strcmp(argv[1],"export") && argc==7 && !strcmp(argv[3],"--roster") && !strcmp(argv[5],"--combat-data")) {
        BtpCombatData *combat=calloc(1,sizeof *combat);BtpCombatProfile rules={0};
        if (combat && btp_roster_load(argv[4],r,error.text) && btp_combat_profile_load(argv[4],&rules,error.text) && btp_combat_data_load(argv[6],combat,&error)) {
            if (make_directory(argv[2])) snprintf(error.text,sizeof error.text,"Export needs a new, writable directory: %.180s",argv[2]);
            else {
                char path[4096];int n=snprintf(path,sizeof path,"%s/content.json",argv[2]);
                BtpPortraits *original_art=btp_portraits_load(argv[4],&error);
                ok=original_art && n>0 && (size_t)n<sizeof path && btp_definitions_export(path,r,combat,&rules,error.text) &&
                    btp_project_export_manifest(argv[2],r->package,r->version,&rules,original_art,&error) && provenance(argv[4],argv[2],&error);
                free(original_art);
                if (ok) printf("Exported %u models to %s; original dependency must be supplied when playing.\n",r->count,argv[2]);
            }
        }
        free(combat);
    } else snprintf(error.text,sizeof error.text,"Unknown or incomplete command (run btp-project for usage)");
    if (!ok) fprintf(stderr,"%s\n",error.text);
    free(r);free(art);free(d);return ok ? 0 : 1;
}
