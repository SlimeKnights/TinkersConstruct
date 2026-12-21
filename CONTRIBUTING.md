# Contributing

## Bugs

Before reporting an issue, search to see if anyone has the same issue. Make sure to check closed issues as well as there is a chance one of them has the solution.
Always test with the latest versions of all relevant mods; chances are the bug you are reporting has been fixed in a later version of Tinkers Construct, Mantle, or even Forge. As of the time of writing this, that version is 1.20.1. Issues for 1.19.2 or older are not accepted unless they also exist on 1.20.1.

Provide clear steps to reproduce the issue, especially in the case of crashes. "_It crashed_", is not useful, "_crash when placing an item in a tinker station_" is useful, and "crash when placing a pickaxe in a tinker station" is even better. If the bug happens on a server, make sure to test in single player, and to test with a normal Forge server if using Sponge Forge.

Do not report bugs using a pull request. Pull requests fixing bugs should always link an existing bug report as that is necessary to track the release status of the fix across supported versions.

### Crashes

For crashes, always provide a crash report. Crash reports should be added using an external site such as https://pastebin.com or https://gist.github.com and linked in the issue to avoid clutter.

### Mod list

Try to minimize the list of mods needed to reproduce the bug. Performance enhancing mods and core mods can be expecially problematic due to their changes to the base Minecraft code, so especially try to remove them to see if it is the cause and provide that information in the report.

OptiFine is especially problematic due to it being closed source and the fact that it makes many unknown changes to Forge internals, so we do not support issues caused by OptiFine.


## Suggestions

While we accept suggestions on GitHub, we ultimately decide what will be added to the mod. This means suggestions may be closed without being added if we don't feel they fit the mod. Follow the relevant issue template for all suggestions to ensure you both provide all the necessary information and have properly considered the suggestion and its place in the mod. All suggestions must target the latest version of the mod, which is currently 1.20.1.

Please also read the [Frequently Asked Questions](https://slimeknights.github.io/faq/), notably [Common Suggestions](https://slimeknights.github.io/faq/common-suggestions/) before making a suggestion. One notable point from the FAQ is do not suggest porting to a future version or a different mod loader.

If you want a better place to discuss ideas, consider joining [the SlimeKnights Discord](https://discord.gg/njGrvuh). This can be a great place to either refine your suggestion before creating it, or to get feedback on how to improve the suggestion to become its own addon.


## Pull requests

Always talk to the developers first before working on pull requests, such as on [the SlimeKnights Discord](https://discord.gg/njGrvuh) or on the relevant issue. Pull requests will only be accepted if they contribute something meaningful and do not hinder maintainability. Furthermore pull requests must be tested and ensure to not break anything.

We typically do not accept pull requests for minor changes such as typos or trivial bug fixes, those tend to be less effort to just fix ourselves over testing a pull request. Additionally, we do not accept pull requests that port the mod to another version as those tend to be more effort to review than to just port ourselves; if you want to help with ports you should contribute regularly to the mod before its time to port to build up trust with our team.

Do not report bugs using a pull request. Pull requests fixing bugs should always link an existing bug report as that is necessary to track the release status of the fix across supported versions along with holding discussion on how the issue should be fixed.

### Older versions

Pull requests for 1.19.2 and 1.18.2 are acceptable provided the relevant bug fix or feature already exists on 1.20.1. For bug fixes, link any relevant issues, pull requests, or commits in the PR descripion. For features, we only accept minor features that are unlikely to affect existing modpacks. Always discuss backports of features or bug fixes first to ensure they will be accepted.

We do not support any versions older than 1.18, including 1.16.5, 1.12.2, or 1.7.10. Some of these versions have community forks where you may direct pull requests.

### Translations

Translation pull requests may be created without prior discussion, though always search for an existing translations first and collaborate if possible. Always target translations towards the latest version, but translations may be accepted on 1.19.2 or 1.18.2 if 1.20.1 is up to date.

Do not translate using an automatic translator such as Google Translate as those translations tend to be filled with errors or use the wrong context. Translations should always be written by someone who is fluent in the target language.