; The rooms, in room-number order: the menu is always room 0.
RoomSlice  .byte SL_MENU, SL_LOOM, SL_ANT, SL_LOOM, SL_SAND, SL_SPARK, SL_WIRE, SL_FOREST, SL_MUSIC, SL_SPARK
RoomInitLo .byte <(MenuInit-1), <(LoomInit-1), <(AntInit-1), <(ReadInit-1), <(SandInit-1), <(SparkInit-1), <(WireInit-1), <(ForestInit-1), <(MusicInit-1), <(MazeInit-1)
RoomInitHi .byte >(MenuInit-1), >(LoomInit-1), >(AntInit-1), >(ReadInit-1), >(SandInit-1), >(SparkInit-1), >(WireInit-1), >(ForestInit-1), >(MusicInit-1), >(MazeInit-1)
RoomWorkLo .byte <(MenuWork-1), <(LoomWork-1), <(AntWork-1), <(ReadWork-1), <(SandWork-1), <(SparkWork-1), <(WireWork-1), <(ForestWork-1), <(MusicWork-1), <(MazeWork-1)
RoomWorkHi .byte >(MenuWork-1), >(LoomWork-1), >(AntWork-1), >(ReadWork-1), >(SandWork-1), >(SparkWork-1), >(WireWork-1), >(ForestWork-1), >(MusicWork-1), >(MazeWork-1)
RoomKernLo .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
RoomKernHi .byte 0, 0, 0, 0, 0, 0, 0, 0, 0, 0
