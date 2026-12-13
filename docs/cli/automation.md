# Config, automation & backup commands

Use the [configuration](../configuration.md) and [automation](../automation.md) references to see what the saved keys mean.

## Configuration and bundles

```powershell
.\lg-ultragear-dimming-fix.exe config path
.\lg-ultragear-dimming-fix.exe config show
.\lg-ultragear-dimming-fix.exe bundle export --output .\profile-backup
```

| Group | Subcommands |
| --- | --- |
| `config` | `show`, `path`, `reset`. Reset restores defaults. |
| `automation` | `show`, `path`, `reset`, `apply-now`. The last command applies automation rules immediately; it isn't a status check. |
| `bundle` | `export --output FOLDER` and `import --input FOLDER`. Import only bundles you trust; it can replace settings and local state. |
