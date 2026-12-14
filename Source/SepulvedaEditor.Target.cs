using UnrealBuildTool;

public class SepulvedaEditorTarget : TargetRules
{
    public SepulvedaEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_5;
        ExtraModuleNames.Add("Sepulveda");
    }
}
