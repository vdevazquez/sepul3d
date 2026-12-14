using UnrealBuildTool;

public class SepulvedaTarget : TargetRules
{
    public SepulvedaTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_5;
        ExtraModuleNames.Add("Sepulveda");
    }
}
