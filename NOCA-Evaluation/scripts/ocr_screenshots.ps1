param([string]$Dir,[string]$Out)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]; $null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime]; $null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]; $null=[Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]
$m=([System.WindowsRuntimeSystemExtensions].GetMethods()|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
function Wait-Op($o,$t){$k=$m.MakeGenericMethod($t).Invoke($null,@($o));$k.Wait();$k.Result}
$en=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('en-US'));$tr=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('tr'))
$r=@()
foreach($f in Get-ChildItem $Dir -Recurse -Filter *.png){
 $s=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
 $st=Wait-Op ($s.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
 $d=Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($st)) ([Windows.Graphics.Imaging.BitmapDecoder])
 $b=Wait-Op ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
 $r+=[pscustomobject]@{file=$f.FullName.Substring($Dir.Length+1).Replace('\','/');w=$b.PixelWidth;h=$b.PixelHeight;en=(Wait-Op ($en.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])).Text;tr=(Wait-Op ($tr.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])).Text}
 $st.Dispose()
}
[IO.File]::WriteAllText($Out,($r|ConvertTo-Json -Depth 3))
"$($r.Count) images"
