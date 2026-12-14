; The menu's title (24 characters) and its rooms (22 characters each).
MenuTitle .byte "    HANDS-ON CA LAB     "
ItemLo  .byte <I0, <I1, <I2, <I3, <I4, <I5, <I6, <I7, <I8
ItemHi  .byte >I0, >I1, >I2, >I3, >I4, >I5, >I6, >I7, >I8
MenuRoom .byte ROOM_LOOM, ROOM_READ, ROOM_ANT, ROOM_SAND, ROOM_SPARK, ROOM_WIRE, ROOM_FOREST, ROOM_MUSIC, ROOM_MAZE
I0      .byte "THE LOOM              "
I1      .byte "READ THE CLOTH        "
I2      .byte "THE ANT               "
I3      .byte "THE SANDPILE          "
I4      .byte "SPARKS                "
I5      .byte "WIRE                  "
I6      .byte "FOREST FIRE           "
I7      .byte "MUSIC BOX             "
I8      .byte "GROWING MAZE          "
