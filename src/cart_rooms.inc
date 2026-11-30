; The rooms, in room-number order. Room 0, where SELECT goes, is the title.
RoomSlice  .byte SL_TITLE, SL_PLAY, SL_DPLAY
RoomInitLo .byte <(TitleInit-1), <(PlayInit-1), <(D_PlayInit-1)
RoomInitHi .byte >(TitleInit-1), >(PlayInit-1), >(D_PlayInit-1)
RoomWorkLo .byte <(TitleWork-1), <(PlayWork-1), <(D_PlayWork-1)
RoomWorkHi .byte >(TitleWork-1), >(PlayWork-1), >(D_PlayWork-1)
RoomKernLo .byte 0, 0, 0
RoomKernHi .byte 0, 0, 0
