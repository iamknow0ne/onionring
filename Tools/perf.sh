AS='var a=AssetDatabase.LoadMainAssetAtPath("Assets/Settings/HDRP High Fidelity.asset"); var so=new SerializedObject(a); so.FindProperty("m_RenderPipelineSettings.FIELD").VAL; so.ApplyModifiedProperties(); return 1;'
S(){ sh Tools/ms.sh "$1" "$(echo $AS | sed "s/FIELD/$2/; s/VAL/$3/")"; python3 Tools/u.py cs 'return UnityStats.drawCalls+" dc "+(UnityStats.triangles/1000)+"k";'; }
S "no prepass occluders" gpuResidentDrawerSettings.useDepthPrepassForOccluders "boolValue=false"
S "no gpu occlusion" gpuResidentDrawerSettings.enableOcclusionCullingInCameras "boolValue=false"
S "grd off" gpuResidentDrawerSettings.mode "intValue=0"
S "grd on" gpuResidentDrawerSettings.mode "intValue=1"
S "occlusion on" gpuResidentDrawerSettings.enableOcclusionCullingInCameras "boolValue=true"
