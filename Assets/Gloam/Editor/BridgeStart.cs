using System; using UnityEditor; using UnityEngine;
// Opens the editor tool bridge for this project only, without touching the machine-wide preference.
[InitializeOnLoad] static class BridgeStart {
    static BridgeStart() { EditorApplication.delayCall += () => {
        foreach (var a in AppDomain.CurrentDomain.GetAssemblies()) { var t = a.GetType("MCPForUnity.Editor.Services.Transport.Transports.StdioBridgeHost"); if (t == null) continue; try { t.GetMethod("StartAutoConnect")?.Invoke(null, null); } catch (Exception e) { Debug.LogWarning("bridge: " + e.Message); } return; } }; }
}
