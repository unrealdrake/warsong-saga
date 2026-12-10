vec_08:
  004500  lea.l    $0.w, a1
  004504  movea.l  (a1)+, a7
  004506  movea.l  (a1), a1
  004508  jmp      (a1)
vec_04:
  00450a  tst.l    $a10008.l
  004510  bne.b    $4518
  004512  tst.w    $a1000c.l
loc_4518:
  004518  bne.b    $4596
  00451a  lea.l    $4598(pc), a5
  00451e  movem.w  (a5)+, d5-d7
  004522  movem.l  (a5)+, a0-a4
  004526  move.b   -$10ff(a1), d0
  00452a  andi.b   #$f, d0
  00452e  beq.b    $4538
  004530  move.l   #$53454741, $2f00(a1)
loc_4538:
  004538  move.w   (a4), d0
  00453a  moveq    #$0, d0
  00453c  movea.l  d0, a6
  00453e  move     a6, usp
  004540  moveq    #$17, d1
loc_4542:
  004542  move.b   (a5)+, d5
  004544  move.w   d5, (a4)
  004546  add.w    d7, d5
  004548  dbra     d1, $4542
  00454c  move.l   (a5)+, (a4)
  00454e  move.w   d0, (a3)
  004550  move.w   d7, (a1)
  004552  move.w   d7, (a2)
loc_4554:
  004554  btst.l   d0, (a1)
  004556  bne.b    $4554
  004558  moveq    #$25, d2
loc_455a:
  00455a  move.b   (a5)+, (a0)+
  00455c  dbra     d2, $455a
  004560  move.w   d0, (a2)
  004562  move.w   d0, (a1)
  004564  move.w   d7, (a2)
loc_4566:
  004566  move.l   d0, -(a6)
  004568  dbra     d6, $4566
  00456c  move.l   (a5)+, (a4)
  00456e  move.l   (a5)+, (a4)
  004570  moveq    #$1f, d3
loc_4572:
  004572  move.l   d0, (a3)
  004574  dbra     d3, $4572
  004578  move.l   (a5)+, (a4)
  00457a  moveq    #$13, d4
loc_457c:
  00457c  move.l   d0, (a3)
  00457e  dbra     d4, $457c
  004582  moveq    #$3, d5
loc_4584:
  004584  move.b   (a5)+, $11(a3)
  004588  dbra     d5, $4584
  00458c  move.w   d0, (a2)
  00458e  movem.l  (a6), d0-d7/a0-a6
  004592  move.w   #$2700, sr
loc_4596:
  004596  bra.b    $4604

loc_4604:
  004604  tst.w    $c00004.l
loc_460a:
  00460a  move.w   $c00004.l, d0
  004610  btst.b   #$1, d0
  004614  bne.b    $460a
  004616  move.w   #$2700, sr
  00461a  cmpi.l   #$53454741, $fffffe00.l
  004624  beq.w    $4678
  004628  lea.l    $1a4.w, a0
  00462c  move.l   (a0), d0
  00462e  addq.l   #$1, d0
  004630  lea.l    $200.w, a0
  004634  sub.l    a0, d0
  004636  asr.l    #$1, d0
  004638  move.w   d0, d2
  00463a  subq.w   #$1, d2
  00463c  swap     d0
  00463e  moveq    #$0, d1
loc_4640:
  004640  add.w    (a0)+, d1
  004642  dbra     d2, $4640
  004646  dbra     d0, $4640
  00464a  tst.w    $18e.w
  00464e  beq.b    $465a
  004650  lea.l    $18e.w, a0
  004654  cmp.w    (a0), d1
  004656  bne.w    $4840
loc_465a:
  00465a  lea.l    $fffe00.l, a1
  004660  move.w   #$7f, d1
loc_4664:
  004664  clr.l    (a1)+
  004666  dbra     d1, $4664
  00466a  move.l   #$53454741, $fffffe00.l
  004674  bra.w    $4678
loc_4678:
  004678  move.w   #$2700, sr
  00467c  lea.l    $ff0000.l, a1
  004682  move.w   #$3f7f, d1
loc_4686:
  004686  clr.l    (a1)+
  004688  dbra     d1, $4686
  00468c  bsr.w    $4a60
  004690  bsr.w    $48f0
  004694  bsr.w    $488c
  004698  bsr.w    $58f2
  00469c  bsr.w    $4f36
  0046a0  bsr.w    $48d6
  0046a4  bsr.w    $4946
  0046a8  bsr.w    $5330
  0046ac  bsr.w    $4ab6
  0046b0  bsr.w    $6416
  0046b4  move.l   #$ffff8094, $ffff800c.l
  0046be  move.l   #$6828, $ffff8010.l
  0046c8  move.l   #$6754, d0
  0046ce  jsr      $485e.l
loc_46d4:
  0046d4  move.w   #$2700, sr
  0046d8  tst.w    $ffff8002.l
  0046de  beq.b    $4704
  0046e0  move.l   #$c04e0000, $c00004.l
  0046ea  move.w   #$888, $c00000.l
  0046f2  move.l   #$c06e0000, $c00004.l
  0046fc  move.w   #$888, $c00000.l
loc_4704:
  004704  bra.b    $4726

loc_4726:
  004726  tst.w    $ffff800a.l
  00472c  bne.b    $4782
  00472e  bsr.w    $5260
  004732  bsr.w    $5b62
  004736  bsr.w    $4f50
  00473a  clr.w    $9180.w
  00473e  tst.w    $b0e2.w
  004742  beq.b    $4748
  004744  subq.w   #$1, $b0e2.w
loc_4748:
  004748  clr.w    $e14e.w
  00474c  move.w   #$0, d1
  004750  move.w   #$10, d2
  004754  jsr      $6432.l
  00475a  movea.l  $ffff8010.l, a1
  004760  jsr      (a1)
  004762  move.w   #$10, d1
  004766  move.w   #$10, d2
  00476a  jsr      $6432.l
  004770  move.w   #$20, d1
  004774  move.w   #$8, d2
  004778  jsr      $6432.l
  00477e  bsr.w    $52e8
loc_4782:
  004782  tst.w    $aec6.w
  004786  bne.b    $478e
  004788  tst.w    $aec4.w
  00478c  beq.b    $47a4
loc_478e:
  00478e  move.l   $ffff8010.l, d1
  004794  cmpi.l   #$6bea, d1
  00479a  beq.b    $47a4
  00479c  jsr      $4878.l
  0047a2  bra.b    $478e
loc_47a4:
  0047a4  bsr.w    $496e
  0047a8  tst.w    $ffff8002.l
  0047ae  beq.b    $47d4
  0047b0  move.l   #$c04e0000, $c00004.l
  0047ba  move.w   #$0, $c00000.l
  0047c2  move.l   #$c06e0000, $c00004.l
  0047cc  move.w   #$0, $c00000.l
loc_47d4:
  0047d4  bsr.w    $4816
  0047d8  tst.w    $ffff8002.l
  0047de  beq.b    $4804
  0047e0  move.l   #$c04e0000, $c00004.l
  0047ea  move.w   #$800, $c00000.l
  0047f2  move.l   #$c06e0000, $c00004.l
  0047fc  move.w   #$800, $c00000.l
loc_4804:
  004804  bsr.w    $534a
  004808  bsr.w    $4ab6
  00480c  addq.w   #$1, $ffff8004.l
  004812  bra.w    $46d4
sub_4816:
  004816  move.w   #$2000, sr
  00481a  clr.w    $ffff8000.l
loc_4820:
  004820  addq.l   #$1, $ae6e.w
  004824  tst.w    $ffff8000.l
  00482a  beq.b    $4820
  00482c  rts      
vec_78:
  00482e  tst.w    $c00004.l
  004834  move.w   #$1, $ffff8000.l
  00483c  rte      
vec_70:
  00483e  rte      
loc_4840:
  004840  move.l   #$c0000000, $c00004.l
  00484a  move.w   #$3f, d1
loc_484e:
  00484e  move.w   #$e, $c00000.l
  004856  dbra     d1, $484e
loc_485a:
  00485a  nop      
  00485c  bra.b    $485a
sub_485e:
  00485e  movea.l  $ffff800c.l, a0
  004864  move.l   $ffff8010.l, -(a0)
  00486a  move.l   a0, $ffff800c.l
  004870  move.l   d0, $ffff8010.l
  004876  rts      
sub_4878:
  004878  movea.l  $ffff800c.l, a0
  00487e  move.l   (a0)+, $ffff8010.l
  004884  move.l   a0, $ffff800c.l
  00488a  rts      
sub_488c:
  00488c  movem.l  d1-d3/a1, -(a7)
  004890  lea.l    $48b0.l, a1
  004896  move.w   #$0, d1
  00489a  move.w   #$12, d3
loc_489e:
  00489e  move.w   (a1)+, d2
  0048a0  bsr.w    $4a18
  0048a4  addq.w   #$1, d1
  0048a6  dbra     d3, $489e
  0048aa  movem.l  (a7)+, d1-d3/a1
  0048ae  rts      

sub_48d6:
  0048d6  move.b   #$40, $a10009.l
  0048de  move.b   #$40, $a1000b.l
  0048e6  move.b   #$40, $a1000d.l
  0048ee  rts      
sub_48f0:
  0048f0  move.w   sr, -(a7)
  0048f2  move.w   #$2700, sr
  0048f6  move.w   #$100, $a11100.l
  0048fe  move.w   #$100, $a11200.l
  004906  lea.l    $a00000.l, a1
  00490c  lea.l    $7e400.l, a0
  004912  move.w   #$1bfe, d0
loc_4916:
  004916  move.b   (a0)+, d7
loc_4918:
  004918  move.b   d7, (a1)
  00491a  move.b   (a1), d6
  00491c  cmp.b    d6, d7
  00491e  bne.b    $4918
  004920  addq.l   #$1, a1
  004922  dbra     d0, $4916
  004926  move.w   #$0, $a11200.l
  00492e  move.w   #$bf, d1
loc_4932:
  004932  nop      
  004934  dbra     d1, $4932
  004938  move.w   #$100, $a11200.l
  004940  bsr.w    $4a0e
  004944  rte      
sub_4946:
  004946  movem.l  a0-a1, -(a7)
  00494a  bsr.w    $4a6c
  00494e  movea.l  a0, a1
  004950  move.w   #$fffc, (a1)+
  004954  move.w   #$0, (a1)+
  004958  move.w   #$0, (a1)+
  00495c  move.w   #$ffff, (a1)+
  004960  move.w   #$1, (a1)+
  004964  bsr.w    $4a74
  004968  movem.l  (a7)+, a0-a1
  00496c  rts      
sub_496e:
  00496e  movem.l  d1-d3/a1-a2, -(a7)
  004972  move.b   $ffff8094.l, $ffff8096.l
  00497c  move.b   $ffff8095.l, $ffff8097.l
  004986  move.b   $ffff8098.l, $ffff809a.l
  004990  move.b   $ffff8099.l, $ffff809b.l
  00499a  bsr.w    $49f6
  00499e  lea.l    $ffff8094.l, a1
  0049a4  lea.l    $a10003.l, a2
  0049aa  bsr.b    $49c4
  0049ac  lea.l    $ffff8098.l, a1
  0049b2  lea.l    $a10005.l, a2
  0049b8  bsr.b    $49c4
  0049ba  bsr.w    $4a0e
  0049be  movem.l  (a7)+, d1-d3/a1-a2
  0049c2  rts      
sub_49c4:
  0049c4  move.b   #$0, (a2)
  0049c8  nop      
  0049ca  nop      
  0049cc  move.b   (a2), d1
  0049ce  lsl.b    #$2, d1
  0049d0  andi.b   #$c0, d1
  0049d4  move.b   #$40, (a2)
  0049d8  nop      
  0049da  nop      
  0049dc  move.b   (a2), d2
  0049de  andi.b   #$3f, d2
  0049e2  or.b     d2, d1
  0049e4  not.b    d1
  0049e6  move.b   d1, d2
  0049e8  move.b   (a1), d3
  0049ea  eor.b    d3, d1
  0049ec  move.b   d2, (a1)
  0049ee  and.b    d2, d1
  0049f0  move.b   d1, $1(a1)
  0049f4  rts      
sub_49f6:
  0049f6  move.w   #$2700, sr
  0049fa  move.w   #$100, $a11100.l
loc_4a02:
  004a02  btst.b   #$0, $a11100.l
  004a0a  bne.b    $4a02
  004a0c  rts      
sub_4a0e:
  004a0e  move.w   #$0, $a11100.l
  004a16  rts      
sub_4a18:
  004a18  movem.l  d1-d2/a0-a1, -(a7)
  004a1c  lea.l    $ffff809c.l, a1
  004a22  move.b   d2, (a1, d1.w)
  004a26  addi.w   #$80, d1
  004a2a  lsl.w    #$8, d1
  004a2c  move.b   d2, d1
  004a2e  bsr.w    $4a6c
  004a32  movea.l  a0, a1
  004a34  move.w   #$fffe, (a1)+
  004a38  move.w   d1, (a1)+
  004a3a  bsr.w    $4a74
  004a3e  movem.l  (a7)+, d1-d2/a0-a1
  004a42  rts      

sub_4a60:
  004a60  move.l   #$ffff80be, $ffff80b6.l
  004a6a  rts      
sub_4a6c:
  004a6c  movea.l  $ffff80b6.l, a0
  004a72  rts      
sub_4a74:
  004a74  move.l   a1, $ffff80b6.l
  004a7a  rts      

sub_4ab6:
  004ab6  movem.l  d0-d6/a1-a5, -(a7)
  004aba  move.w   sr, -(a7)
  004abc  move.w   #$2700, sr
  004ac0  lea.l    $ffff80be.l, a1
  004ac6  movea.l  $ffff80b6.l, a2
  004acc  lea.l    $c00004.l, a3
  004ad2  lea.l    $c00000.l, a4
  004ad8  move.l   a2, d1
  004ada  subi.l   #$ffff80be, d1
  004ae0  cmp.l    $ffff80ba.l, d1
  004ae6  bcs.b    $4aee
  004ae8  move.l   d1, $ffff80ba.l
loc_4aee:
  004aee  cmpa.l   a1, a2
  004af0  bcs.w    $4eae
  004af4  beq.w    $4eae
  004af8  move.w   (a1)+, d1
  004afa  cmpi.w   #$fff7, d1
  004afe  bcc.b    $4b1a
  004b00  move.w   d1, d5
  004b02  andi.w   #$3fff, d5
  004b06  ori.w    #$4000, d5
  004b0a  move.w   d5, (a3)
  004b0c  move.w   d1, d5
  004b0e  andi.w   #$c000, d5
  004b12  rol.w    #$2, d5
  004b14  move.w   d5, (a3)
  004b16  move.w   (a1)+, (a4)
  004b18  bra.b    $4aee
loc_4b1a:
  004b1a  lea.l    $23b00.l, a5
  004b20  subi.w   #$fff7, d1
  004b24  lsl.w    #$2, d1
  004b26  movea.l  (a5, d1.w), a5
  004b2a  jmp      (a5)

loc_4eae:
  004eae  bsr.w    $4a60
  004eb2  move.w   (a7)+, sr
  004eb4  movem.l  (a7)+, d0-d6/a1-a5
  004eb8  rts      

sub_4f36:
  004f36  movem.l  d1/a1, -(a7)
  004f3a  lea.l    $ffff8cc4.l, a1
  004f40  move.w   #$9f, d1
loc_4f44:
  004f44  clr.l    (a1)+
  004f46  dbra     d1, $4f44
  004f4a  movem.l  (a7)+, d1/a1
  004f4e  rts      
sub_4f50:
  004f50  movem.l  a0-a1, -(a7)
  004f54  bsr.w    $4a6c
  004f58  movea.l  a0, a1
  004f5a  move.w   #$fff9, (a1)+
  004f5e  move.w   #$f000, (a1)+
  004f62  move.l   #$ffff8cc4, (a1)+
  004f68  move.w   #$140, (a1)+
  004f6c  bsr.w    $4a74
  004f70  movem.l  (a7)+, a0-a1
  004f74  rts      

sub_5260:
  005260  movem.l  d0/a0, -(a7)
  005264  lea.l    $ffff8cc4.l, a0
  00526a  move.w   a0, $ffff8f46.l
  005270  moveq    #$0, d0
  005272  move.w   d0, (a0)+
  005274  move.w   d0, (a0)+
  005276  move.b   d0, $ffff8f48.l
  00527c  clr.w    $ffff8cc2.l
  005282  movem.l  (a7)+, d0/a0
  005286  rts      

sub_52e8:
  0052e8  movem.l  a1, -(a7)
  0052ec  movea.w  $ffff8f46.l, a1
  0052f2  move.b   #$0, -$5(a1)
  0052f8  movem.l  (a7)+, a1
  0052fc  rts      

sub_5330:
  005330  clr.w    $ffff8f4c.l
  005336  clr.w    $ffff8f4e.l
  00533c  clr.w    $ffff8f50.l
  005342  clr.w    $ffff8f52.l
  005348  rts      
sub_534a:
  00534a  movem.l  a0-a1, -(a7)
  00534e  move.w   sr, -(a7)
  005350  move.w   #$2700, sr
  005354  move.w   $ffff8f4c.l, d0
  00535a  add.w    $ffff8f5c.l, d0
  005360  neg.w    d0
  005362  swap     d0
  005364  move.w   $ffff8f50.l, d0
  00536a  add.w    $ffff8f5c.l, d0
  005370  neg.w    d0
  005372  move.l   #$78000003, $c00004.l
  00537c  move.l   d0, $c00000.l
  005382  move.w   $ffff8f4e.l, d0
  005388  add.w    $ffff8f5e.l, d0
  00538e  swap     d0
  005390  move.w   $ffff8f52.l, d0
  005396  add.w    $ffff8f5e.l, d0
  00539c  move.l   #$40000010, $c00004.l
  0053a6  move.l   d0, $c00000.l
  0053ac  move.w   (a7)+, sr
  0053ae  movem.l  (a7)+, a0-a1
  0053b2  rts      

sub_58f2:
  0058f2  movem.l  d1/a1, -(a7)
  0058f6  lea.l    $ffff8f92.l, a1
  0058fc  move.w   #$1f, d1
loc_5900:
  005900  clr.l    (a1)+
  005902  dbra     d1, $5900
  005906  movem.l  (a7)+, d1/a1
  00590a  rts      

sub_5b62:
  005b62  movem.l  a0-a1, -(a7)
  005b66  bsr.w    $4a6c
  005b6a  movea.l  a0, a1
  005b6c  move.w   #$fffa, (a1)+
  005b70  move.w   #$0, (a1)+
  005b74  move.l   #$ffff8f92, (a1)+
  005b7a  move.w   #$40, (a1)+
  005b7e  bsr.w    $4a74
  005b82  movem.l  (a7)+, a0-a1
  005b86  rts      

sub_6416:
  006416  movem.l  d1/a1, -(a7)
  00641a  movea.w  #$9182, a1
  00641e  move.w   #$63, d1
loc_6422:
  006422  clr.w    (a1)
  006424  adda.w   #$4a, a1
  006428  dbra     d1, $6422
  00642c  movem.l  (a7)+, d1/a1
  006430  rts      
sub_6432:
  006432  move.w   d1, $ffff917e.l
  006438  move.w   d1, d3
  00643a  lea.l    $ffff9182.l, a6
  006440  mulu.w   #$4a, d3
  006444  adda.w   d3, a6
  006446  subq.w   #$1, d2
loc_6448:
  006448  tst.w    (a6)
  00644a  beq.b    $645c
  00644c  lea.l    $23b00.l, a5
  006452  movea.w  (a6), a0
  006454  jsr      (a0)
  006456  addq.w   #$1, $ffff9180.l
loc_645c:
  00645c  addq.w   #$1, $ffff917e.l
  006462  adda.w   #$4a, a6
  006466  dbra     d2, $6448
  00646a  rts      

sub_b550:
  00b550  bsr.w    $b5a6
  00b554  bsr.w    $b5c8
  00b558  rts      

sub_b5a6:
  00b5a6  movem.l  d1-d2/a1, -(a7)
  00b5aa  moveq    #$0, d3
  00b5ac  move.l   d3, d4
  00b5ae  lea.l    $ff317c.l, a1
  00b5b4  lsl.w    #$6, d2
  00b5b6  add.w    d2, d1
  00b5b8  add.w    d1, d1
  00b5ba  move.b   (a1, d1.w), d3
  00b5be  move.b   $1(a1, d1.w), d4
  00b5c2  movem.l  (a7)+, d1-d2/a1
  00b5c6  rts      
sub_b5c8:
  00b5c8  movem.l  d3-d5, -(a7)
  00b5cc  move.w   d3, d5
  00b5ce  lea.l    $ff517c.l, a0
  00b5d4  lsl.w    #$6, d3
  00b5d6  lsl.w    #$2, d4
  00b5d8  add.w    d3, d4
  00b5da  adda.w   d4, a0
  00b5dc  movea.l  (a0), a0
  00b5de  moveq    #$0, d0
  00b5e0  cmpa.l   #$0, a0
  00b5e6  beq.b    $b5f8
  00b5e8  cmpi.b   #$ff, d5
  00b5ec  beq.b    $b5f8
  00b5ee  btst.b   #$1, $2(a0)
  00b5f4  bne.b    $b5f8
  00b5f6  moveq    #$1, d0
loc_b5f8:
  00b5f8  tst.w    d0
  00b5fa  movem.l  (a7)+, d3-d5
  00b5fe  rts      

sub_b61e:
  00b61e  lea.l    $2c542.l, a0
  00b624  move.w   d1, d0
  00b626  lsl.w    #$7, d0
  00b628  adda.w   d0, a0
  00b62a  rts      

  01be20  dc.w     $f803
  01be22  subi.b   #$5, d0
  01be26  ori.b    #$7, d0
  01be2a  ori.b    #$a, d0
  01be2e  dc.w     $fc00
  01be30  dc.w     $f80f
  01be32  dc.w     $f800
  01be34  dc.w     $fc0e
  01be36  dc.w     $f800
  01be38  movem.l  d1-d2/a1, -(a7)
  01be3c  clr.w    $e36e.w
  01be40  lea.l    $f326.w, a1
loc_1be44:
  01be44  move.w   (a1)+, d1
  01be46  bmi.w    $1be68
  01be4a  move.w   (a1)+, d2
  01be4c  jsr      $b550.l
  01be52  moveq    #$0, d1
  01be54  move.b   $0(a0), d1
  01be58  jsr      $b61e.l
  01be5e  move.w   $66(a0), d0
  01be62  add.w    d0, $e36e.w
  01be66  bra.b    $1be44
loc_1be68:
  01be68  movem.l  (a7)+, d1-d2/a1
  01be6c  rts      
