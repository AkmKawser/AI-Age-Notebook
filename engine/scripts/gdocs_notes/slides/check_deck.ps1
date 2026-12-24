# Render a deck with PowerPoint, report text that overflows its box, and make contact sheets.
#   powershell -File check_deck.ps1 -Deck <deck.pptx> -Out <folder>
param([Parameter(Mandatory)][string]$Deck, [Parameter(Mandatory)][string]$Out)
New-Item -ItemType Directory -Force $Out | Out-Null
$app = New-Object -ComObject PowerPoint.Application
$p = $app.Presentations.Open($Deck, $true, $false, $false)
$n = $p.Slides.Count
$bad = 0
foreach ($s in $p.Slides) {
  foreach ($sh in $s.Shapes) {
    if ($sh.HasTextFrame -and $sh.TextFrame.HasText) {
      $t = $sh.TextFrame.TextRange
      if ($t.BoundHeight -gt $sh.Height + 4) {
        $bad++
        if ($bad -le 25) { "overflow slide $($s.SlideIndex): $([int]$t.BoundHeight)>$([int]$sh.Height) $($t.Text.Substring(0, [Math]::Min(50, $t.Text.Length)))" }
      }
    }
  }
  $s.Export((Join-Path $Out ('s{0:D4}.png' -f $s.SlideIndex)), 'PNG', 640, 360)
  if ($s.SlideIndex % 50 -eq 0) { "rendered $($s.SlideIndex)/$n" }
}
$p.Close()
"slides: $n  overflows: $bad"
python -X utf8 -c "
import sys,glob,os
from PIL import Image
f=sorted(glob.glob(os.path.join(sys.argv[1],'s*.png')))
for k in range(0,len(f),48):
    page=Image.new('RGB',(6*320,8*180),'white')
    for i,p in enumerate(f[k:k+48]):
        page.paste(Image.open(p).resize((318,178)),((i%6)*320,(i//6)*180))
    page.save(os.path.join(sys.argv[1],'sheet%02d.jpg'%(k//48+1)),quality=80)
print('sheets:',(len(f)+47)//48)
" $Out
