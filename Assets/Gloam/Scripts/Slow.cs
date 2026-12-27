#if UNITY_EDITOR || DEVELOPMENT_BUILD
using UnityEngine; using Unity.Profiling; using System.Text; using System.Collections.Generic;
namespace Gloam {
// logs what the slow frames were spending their time on
public class Slow : MonoBehaviour { static readonly string[] N={"Physics.Simulate","PhysicsFixedUpdate","Physics.Processing","Animators.Update","MeshSkinning.Update","Cloth.Update","ParticleSystem.Update","GC.Collect","BehaviourUpdate","LateBehaviourUpdate","Gfx.WaitForPresentOnGfxThread","Gfx.WaitForRenderThread","Shader.CreateGPUProgram","CreateGpuProgram","Loading.ReadObject","Mesh.Bake Collision Mesh","Mesh.BakeCollisionMesh","PhysX.PxsRigidBody","NavMeshManager","HDRenderPipelineRenderCamera","Audio.Update","UpdateRendererBoundingVolumes","Instantiate","Physics.UpdateBodies","Metal.CreateRenderPipelineState","Gfx.CreateGraphicsPipelineState","CreateGraphicsPipelineImpl"}; List<ProfilerRecorder> r=new List<ProfilerRecorder>(); public static StringBuilder log=new StringBuilder(); public static List<float> ms=new List<float>(); int drops;
  void OnEnable(){ log.Length=0; ms.Clear(); foreach(var n in N){ var q=new ProfilerRecorder(n,1,ProfilerRecorderOptions.Default|ProfilerRecorderOptions.SumAllSamplesInFrame); q.Start(); r.Add(q); } }
  void OnDisable(){ foreach(var q in r) q.Dispose(); r.Clear(); }
  void Update(){ float t=Time.unscaledDeltaTime*1000; ms.Add(t); if(t<70||log.Length>9000) return; log.Append(Time.time.ToString("0.0")+"s "+t.ToString("0")+" ms:"); for(int i=0;i<N.Length;i++) if(r[i].Valid&&r[i].LastValue>3000000) log.Append(" "+N[i]+" "+(r[i].LastValue/1e6).ToString("0")); int al=0; foreach(var a in Actor.all) if(a.alive) al++; log.Append(" | actors "+al+" rb "+FindObjectsByType<Rigidbody>().Length+"\n"); }
}
}
#endif
