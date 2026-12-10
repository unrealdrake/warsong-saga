  00e8f0  dc.w     $00da
  00e8f2  movea.w  $28(a6), a2
  00e8f6  tst.w    $ffff8008.l
  00e8fc  beq.b    $e928
  00e8fe  move.w   #$100, $a11100.l
  00e906  btst.b   #$0, $a11100.l
  00e90e  bne.b    $e906
  00e910  move.b   #$0, $a01ffe.l
  00e918  move.b   #$28, $a01fff.l
  00e920  move.w   #$0, $a11100.l
  00e928  jsr      $6722.l
  00e92e  btst.b   #$0, d0
