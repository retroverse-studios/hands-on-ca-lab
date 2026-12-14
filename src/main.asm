; Hands-on CA Lab: cellular automata, a room each. Built on the lab kit
; (kit/KIT.md explains every part). It opens on the kit's menu until the
; rooms are enough for a map.

        processor 6502

SLICES          = 16            ; 32K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; the menu, room 0
SL_DATA         = 1             ; help pages: the kit reads them from this slice
SL_LOOM         = 2             ; The Loom, and Read the cloth, which shares its weaving
SL_ANT          = 3             ; The Ant
SL_SAND         = 4             ; The Sandpile
SP_BANK         = 1             ; the RAM bank the Sandpile keeps its grains in, and Sparks its cells
SL_SPARK        = 5             ; Sparks
SL_WIRE         = 6             ; Wire
SL_FOREST       = 7             ; Forest fire
SL_MUSIC        = 8             ; Music box
KIT_SCANLINES   = 1             ; the picture does not flicker
KIT_NO_MULTIPLY = 1             ; no room multiplies: no tables
KIT_NO_CELLS    = 1             ; no room shades squares

        include "kit_defs.inc"

NITEMS          = 9             ; entries on the menu
ROOM_LOOM       = 1             ; room numbers: the order of the tables in cart_rooms.inc
ROOM_ANT        = 2
ROOM_READ       = 3
ROOM_SAND       = 4
ROOM_SPARK      = 5
ROOM_WIRE       = 6
ROOM_FOREST     = 7
ROOM_MUSIC      = 8
ROOM_MAZE       = 9
HELP_LOOM       = 0             ; help page numbers: the order in tools/make_tables.py
HELP_ANT        = 1
HELP_READ       = 2
HELP_SAND       = 3
HELP_SPARK      = 4
HELP_WIRE       = 5
HELP_FOREST     = 6
HELP_MUSIC      = 7
HELP_MAZE       = 8

; Twelve bytes, a row of the picture, for CaPutRow in the fixed slice. Every
; room that writes whole rows keeps them first among its variables.
CAROW           = ROOMZP
; Sparks' two rows of six bytes for BbPut in the fixed slice: a row's new
; lit cells, and the cells that were lit before.
BBNEW           = ROOMZP+12
BBC             = ROOMZP+18
; Wire's row of six bytes of wire, for WwRow and WwPut.
WWW             = ROOMZP+24

; Each room's variables, laid over one another from ROOMZP. Only one room
; runs at a time. Each block must end by $F4, to leave the stack 12 bytes.
        org ROOMZP
        include "kit_menu_zp.inc"
MENUZP_END
        org ROOMZP
        include "rooms/loom_zp.inc"
LOOMZP_END
        include "rooms/read_zp.inc"     ; Read the cloth: the Loom's variables and some more
READZP_END
        org ROOMZP
        include "rooms/sand_zp.inc"
SANDZP_END
        org ROOMZP
        include "rooms/spark_zp.inc"
SPARKZP_END
        org ROOMZP
        include "rooms/wire_zp.inc"
WIREZP_END
        org ROOMZP
        include "rooms/forest_zp.inc"
FORESTZP_END
        org ROOMZP
        include "rooms/music_zp.inc"
MUSICZP_END
        org ROOMZP
        include "rooms/ant_zp.inc"
ANTZP_END
        IF MENUZP_END > $F4 || LOOMZP_END > $F4 || ANTZP_END > $F4 || READZP_END > $F4 || SANDZP_END > $F4 || SPARKZP_END > $F4 || WIREZP_END > $F4 || FORESTZP_END > $F4 || MUSICZP_END > $F4
            ECHO "a room's variables leave under 12 bytes for the stack"
            ERR
        ENDIF
ZPEND   = READZP_END            ; the deepest block, for the tests' stack check

        seg code

        org SL_MENU * $800
        rorg $F000
        include "kit_menu.inc"

        org SL_DATA * $800
        rorg $F000
        include "help.inc"

        org SL_LOOM * $800
        rorg $F000
        include "rooms/loom.inc"
        include "rooms/read.inc"
        ECHO "slice 2, The Loom and Read the cloth:", [$F800 - *]d, "bytes free"

        org SL_ANT * $800
        rorg $F000
        include "rooms/ant.inc"
        ECHO "slice 3, The Ant:", [$F800 - *]d, "bytes free"

        org SL_SAND * $800
        rorg $F000
        include "rooms/sand.inc"
        ECHO "slice 4, The Sandpile:", [$F800 - *]d, "bytes free"

        org SL_SPARK * $800
        rorg $F000
        include "rooms/spark.inc"
        include "rooms/maze.inc"
        ECHO "slice 5, Sparks and the Growing maze:", [$F800 - *]d, "bytes free"

        org SL_WIRE * $800
        rorg $F000
        include "rooms/wire.inc"
        ECHO "slice 6, Wire:", [$F800 - *]d, "bytes free"

        org SL_FOREST * $800
        rorg $F000
        include "rooms/forest.inc"
        ECHO "slice 7, Forest fire:", [$F800 - *]d, "bytes free"

        org SL_MUSIC * $800
        rorg $F000
        include "rooms/music.inc"
        ECHO "slice 8, Music box:", [$F800 - *]d, "bytes free"

; The empty slices, up to the fixed one.
        org 9 * $800
        rorg $F000
        ds (SLICES - 10) * $800, $FF

        include "kit_fixed.inc"
