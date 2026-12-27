using UnityEditor; using UnityEngine;
namespace Gloam.Ed {
// short sounds sit ready in memory untouched, long ones stay packed; the score is read from disk as it plays
public class SoundImport : AssetPostprocessor {
  void OnPreprocessAudio(){ if(!assetPath.Contains("Gloam/Resources/A/")) return; var a=(AudioImporter)assetImporter; string n=System.IO.Path.GetFileNameWithoutExtension(assetPath); long kb=new System.IO.FileInfo(assetPath).Length/1024; bool score=n.StartsWith("m_"),longer=kb>420; var s=a.defaultSampleSettings; s.loadType=score?AudioClipLoadType.Streaming:longer?AudioClipLoadType.CompressedInMemory:AudioClipLoadType.DecompressOnLoad; s.compressionFormat=longer||score?AudioCompressionFormat.Vorbis:AudioCompressionFormat.PCM; s.quality=.85f; s.sampleRateSetting=AudioSampleRateSetting.PreserveSampleRate; s.preloadAudioData=!score; a.defaultSampleSettings=s; a.loadInBackground=false; a.forceToMono=false; a.ambisonic=false; }
}
}
