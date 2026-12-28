using UnityEditor; using UnityEngine;
// Naming-based import settings, so every texture and clip arrives set up the same way.
class ImportRules : AssetPostprocessor {
    void OnPreprocessTexture() {
        var t = (TextureImporter)assetImporter; string p = assetPath, l = p.ToLowerInvariant();
        if (p.Contains("/Resources/Fire/")) { t.sRGBTexture = false; t.maxTextureSize = 4096; t.wrapMode = TextureWrapMode.Clamp; t.mipmapEnabled = true; t.anisoLevel = 4; t.alphaIsTransparency = false; t.textureCompression = TextureImporterCompression.CompressedHQ; t.npotScale = TextureImporterNPOTScale.ToNearest; return; }
        if (!(p.StartsWith("Assets/Gloam/Art") || p.StartsWith("Assets/ThirdParty")) || p.Contains("/Layers/")) return;
        string n = System.IO.Path.GetFileNameWithoutExtension(l);
        bool nor = n.EndsWith("_normal") || n.EndsWith("_normals") || n.EndsWith("_nm") || n.EndsWith("_n") || n.Contains("normal");
        bool lin = n.EndsWith("_mask") || n.EndsWith("_height") || n.EndsWith("_ao") || n.Contains("metal") && !n.EndsWith("albedo") || n.Contains("occlusion") || n.EndsWith("_arm");
        if (nor) t.textureType = TextureImporterType.NormalMap; else if (lin) t.sRGBTexture = false;
        t.maxTextureSize = l.Contains("/4k/") ? 4096 : 2048; t.anisoLevel = 8; t.mipmapEnabled = true; t.streamingMipmaps = true;
        t.textureCompression = TextureImporterCompression.CompressedHQ;
        if (n.EndsWith("_height")) { t.maxTextureSize = 1024; }
        if (l.Contains("/cards/")) { t.alphaIsTransparency = !nor && !lin; t.mipMapsPreserveCoverage = !nor && !lin; t.alphaTestReferenceValue = .4f; }
    }
    void OnPreprocessModel() {
        var m = (ModelImporter)assetImporter; if (!assetPath.StartsWith("Assets/Gloam/Art")) return;
        m.materialImportMode = assetPath.Contains("/Models/") ? ModelImporterMaterialImportMode.ImportViaMaterialDescription : ModelImporterMaterialImportMode.None;  m.importCameras = m.importLights = false; m.isReadable = true;
        if (!assetPath.Contains("/Rigged/")) { m.animationType = ModelImporterAnimationType.None; m.importAnimation = false; }
    }
}
