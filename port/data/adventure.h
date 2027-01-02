#ifndef BTP_ADVENTURE_H
#define BTP_ADVENTURE_H
#include "data/resources.h"
#include "data/definitions.h"
#include "data/adventure_limits.h"

/* Bounded, immutable authored scenes. Visual tiles and rule tiles are
   separate: artwork never determines whether a roof can be walked through. */
typedef struct { char id[64],image[64];uint16_t graphic;uint8_t key,sheet,terrain,color; } BtpSceneTile;
typedef struct { char id[64],name[25],image[64];uint8_t x,y,person;uint16_t event,icon; } BtpSceneEntrance;
typedef struct {
    char id[64],name[64];unsigned origin_x,origin_y;
    BtpMap visual,rules;uint16_t cells[4096];
    unsigned entrance_count,world,explore_offset,explore_width,explore_height;BtpSceneEntrance entrances[64];
} BtpScene;
typedef struct { char id[64],name[64];unsigned width,height,base,explore_offset,wading_tiles; } BtpAuthoredWorld;
typedef struct { char id[64],name[64];uint16_t cells[64]; } BtpJigsaw;
typedef struct { char id[64],name[32],image[64];uint16_t graphic;uint8_t record[17]; } BtpScenePerson;
typedef struct { char id[64];unsigned count;uint16_t stock[256]; } BtpSceneShop;
enum { BTP_OBJECTIVE_INACTIVE, BTP_OBJECTIVE_ACTIVE, BTP_OBJECTIVE_COMPLETE, BTP_OBJECTIVE_FAILED };
typedef struct { char id[64],title[49],text[385];unsigned active,complete,explicit_state,initial; } BtpObjective;
typedef struct { char id[64],name[64];unsigned boolean,initial,maximum; } BtpMissionVariable;
/* Rectangles are in local or planet tiles. A placed town keeps its own
   offset so moving it in the editor moves its regions and changes too. */
typedef struct { unsigned map,world,x,y,width,height; } BtpArea;
typedef struct { char id[64],name[64];BtpArea area;unsigned tile; } BtpTerrainChange;
typedef struct {
    char id[64],name[64];unsigned world,tile,kind,period,count;
    uint16_t stops[BTP_WORLD_STOPS][2],event;
    /* Indexed by the saved stop, including repeat visits to the same cell. */
    uint16_t stop_tiles[BTP_WORLD_STOPS];
} BtpWorldActor;
typedef struct { char id[64],name[64];unsigned from,map,x,y,minutes; } BtpTravelLink;
typedef struct { char id[64];unsigned minute;uint16_t event; } BtpWorldEvent;
enum { BTP_CONTRACT_OFFERED, BTP_CONTRACT_ACTIVE, BTP_CONTRACT_PAID, BTP_CONTRACT_ABANDONED };
enum { BTP_CONTRACT_ACCEPT, BTP_CONTRACT_SETTLE, BTP_CONTRACT_ABANDON };
typedef struct {
    char id[64],name[64];
    unsigned objective,license,evidence,fee,pay,deduction,mech,damage_fee;
    unsigned issue_panel,issue_loss,point_fee;
} BtpContract;
typedef struct {
    char id[64],name[64];BtpArea area;unsigned repeat,kind,change,active;
    uint16_t enter,leave; /* BTP_EVENT_NODES means no trigger. */
} BtpMissionRegion;
enum { BTP_CONDITION_FLAG, BTP_CONDITION_VARIABLE, BTP_CONDITION_OBJECTIVE, BTP_CONDITION_REGION,
    BTP_CONDITION_GROUP_ALIVE, BTP_CONDITION_GROUP_DESTROYED, BTP_CONDITION_GROUP_DEPLOYED,
    BTP_CONDITION_GROUP_ARRIVED, BTP_CONDITION_COMBAT_ROUND,
    BTP_CONDITION_CREDITS, BTP_CONDITION_PARTY_SKILL, BTP_CONDITION_HAS_KIT,
    BTP_CONDITION_MINUTES, BTP_CONDITION_CHANGED, BTP_CONDITION_ENABLED,
    BTP_CONDITION_STOP, BTP_CONDITION_STOCK, BTP_CONDITION_CONTRACT, BTP_CONDITION_LOAN_CHARGE,
    BTP_CONDITION_DEBT, BTP_CONDITION_EARNINGS, BTP_CONDITION_DEDUCTIONS, BTP_CONDITION_OWNS,
    BTP_CONDITION_RECRUITED, BTP_CONDITION_UNIT_STATE, BTP_CONDITION_REPAIR_LEFT, BTP_CONDITION_GROUP_KILLS };
typedef struct { unsigned kind,argument,compare,value; } BtpMissionCondition;
typedef struct { uint8_t x,y,infantry;uint16_t definition; } BtpSceneEnemy;
typedef struct {
    char id[64];unsigned map,x,y,count,scripted,practice_mech,arc_mech,arc_facing;BtpSceneEnemy enemies[12];
} BtpSceneBattle;
enum { BTP_SIDE_HOSTILE, BTP_SIDE_FRIENDLY, BTP_SIDE_NEUTRAL };
enum { BTP_HOOK_START, BTP_HOOK_ROUND_START, BTP_HOOK_ROUND_END, BTP_HOOK_DESTROYED, BTP_HOOK_ARRIVAL };
enum { BTP_UNIT_READY, BTP_UNIT_ACTIVE, BTP_UNIT_ARRIVED, BTP_UNIT_DESTROYED, BTP_UNIT_DISABLED, BTP_UNIT_WITHDRAWN };
enum { BTP_UNIT_DISABLE, BTP_UNIT_REPAIR };
enum { BTP_MEMBER_EMPTY, BTP_MEMBER_ALIVE, BTP_MEMBER_DESTROYED, BTP_MEMBER_ARRIVED, BTP_MEMBER_DISABLED };
typedef struct { char id[64],name[64];unsigned group,member,disabled,rounds; } BtpTacticalUnit;
typedef struct {
    BtpSceneEnemy unit;
    unsigned waypoint_count,movement,named,spotter;uint8_t waypoints[BTP_ACTOR_WAYPOINTS][2];
} BtpMissionActor;
typedef struct {
    char id[64],name[64];unsigned battle,side,reserve,count,finite,stock,repeatable;
    BtpMissionActor actors[12];
} BtpCombatGroup;
typedef struct {
    char id[64];unsigned battle,when,group,first,every,repeat;uint16_t event;
} BtpCombatHook;
typedef enum { BTP_EVENT_END, BTP_EVENT_SAY, BTP_EVENT_CHOICE, BTP_EVENT_IF,
    BTP_EVENT_FLAG, BTP_EVENT_REWARD, BTP_EVENT_RECRUIT, BTP_EVENT_TRANSFER,
    BTP_EVENT_SHOP, BTP_EVENT_BATTLE, BTP_EVENT_LUA, BTP_EVENT_FINISH, BTP_EVENT_PICTURE,
    BTP_EVENT_REPAIR, BTP_EVENT_REARM, BTP_EVENT_HEAL, BTP_EVENT_SALVAGE,
    BTP_EVENT_VARIABLE, BTP_EVENT_OBJECTIVE, BTP_EVENT_CHECK,
    BTP_EVENT_REINFORCE, BTP_EVENT_BATTLE_END,
    BTP_EVENT_CALL, BTP_EVENT_RETURN, BTP_EVENT_CHI_NATIVE, BTP_EVENT_CHI_IF,
    BTP_EVENT_CHI_SOUND, BTP_EVENT_CHI_FILM,
    BTP_EVENT_TERRAIN, BTP_EVENT_ACTOR, BTP_EVENT_TRAVEL, BTP_EVENT_WAIT,
    BTP_EVENT_CONTRACT, BTP_EVENT_PAY_DEBT, BTP_EVENT_TACTICAL_UNIT, BTP_EVENT_LOAN_STRAIN, BTP_EVENT_HANGAR, BTP_EVENT_OWNED_SERVICE, BTP_EVENT_LOAD_GAME, BTP_EVENT_SUPPLY, BTP_EVENT_PAYMENT } BtpEventOp;
typedef struct {
    char id[64],text[1024],labels[BTP_EVENT_OPTIONS][25];
    char image[64],heading[39];uint16_t picture;
    uint16_t next[BTP_EVENT_OPTIONS];
    unsigned op,argument,value,x,y,count,portrait,sound;
    BtpMissionCondition conditions[BTP_CONDITIONS];
} BtpEventNode;
typedef struct {
    unsigned loaded,map_count,tile_count,person_count,shop_count,battle_count,node_count,flag_count;
    unsigned version,local_count,jigsaw_count,world_count,explore_cells,objective_count;
    BtpObjective objectives[BTP_OBJECTIVES];
    unsigned mission_state,variable_count,region_count;
    BtpMissionVariable variables[BTP_VARIABLES];
    BtpMissionRegion regions[BTP_REGIONS];
    unsigned living,change_count,actor_count,link_count,schedule_count;
    BtpTerrainChange changes[BTP_TERRAIN_CHANGES];
    BtpWorldActor actors[BTP_WORLD_ACTORS];
    BtpTravelLink links[BTP_TRAVEL_LINKS];
    BtpWorldEvent schedule[BTP_WORLD_EVENTS];
    unsigned progress,contract_count,tactical_count;
    BtpContract contracts[BTP_CONTRACTS];
    BtpTacticalUnit tactical[BTP_TACTICAL_UNITS];
    unsigned combat_missions,group_count,hook_count;
    BtpCombatGroup groups[BTP_COMBAT_GROUPS];BtpCombatHook hooks[BTP_COMBAT_HOOKS];
    BtpAuthoredWorld worlds[BTP_WORLDS];
    uint8_t source_digest[32];
    unsigned start_map,start_x,start_y,start_event,credits,party_count;
    uint8_t party[8];uint16_t mechs[8]; /* 256 means on foot. */
    BtpSceneTile tiles[BTP_SCENE_TILES];
    BtpScene *maps; /* Owns local maps followed by the compiled sectors in world order. */
    BtpJigsaw jigsaws[BTP_JIGSAWS];
    BtpScenePerson people[BTP_SCENE_PEOPLE];BtpSceneShop shops[BTP_SCENE_SHOPS];
    BtpSceneBattle battles[BTP_SCENE_BATTLES];BtpEventNode nodes[BTP_EVENT_NODES];
    char flags[BTP_EVENT_FLAGS][64];
} BtpAdventure;
/* out is zero-initialized or owns a previously loaded adventure. */
int btp_adventure_load(const char *path,const BtpDefinitions *definitions,BtpAdventure *out,char error[256]);
int btp_scene_stand(const BtpScene *scene,int x,int y,int mech);
/* Compiled world sectors keep the original tactical window small. Tile IDs
   remain 16-bit throughout composition and graphics never become rule IDs. */
int btp_adventure_world_at(const BtpAdventure *adventure,unsigned world,int x,int y);
uint8_t btp_scene_rule(const BtpSceneTile *tile);
const BtpSceneTile *btp_scene_tile(const BtpAdventure *adventure,const BtpScene *scene,int x,int y);
/* The loader and both renderers share each panel's word wrapping. */
unsigned btp_picture_lines(const char *text,char lines[4][39]);
unsigned btp_event_lines(const char *text,char lines[96][28]);
#endif
