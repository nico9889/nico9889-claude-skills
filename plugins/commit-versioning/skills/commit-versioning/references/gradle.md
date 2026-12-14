# Gradle / Android integration

Put the logic in `buildSrc` so every module can use it and it can be unit-tested. Use a package
name other than `build` (a `build/` ignore rule would hide it).

## buildSrc/build.gradle.kts

```kotlin
plugins {
    `kotlin-dsl`
}

repositories {
    mavenCentral()
}

dependencies {
    testImplementation(kotlin("test-junit"))
}
```

## buildSrc/src/main/kotlin/versioning/CommitVersion.kt

```kotlin
package versioning

data class Version(val major: Int, val minor: Int, val patch: Int) {
    override fun toString() = "$major.$minor.$patch"

    companion object {
        val ZERO = Version(0, 0, 0)
        private val TAG = Regex("""v(\d+)\.(\d+)\.(\d+)""")

        /** A release tag, `v1.2.3`; `null` for any other name. */
        fun ofTag(tag: String): Version? =
            TAG.matchEntire(tag.trim())?.destructured?.let { (a, b, c) -> Version(a.toInt(), b.toInt(), c.toInt()) }
    }
}

enum class Bump { MAJOR, MINOR, PATCH }

private val HEADER = Regex("""^(\w+)(\([^)]*\))?(!)?:""")

fun bumpOf(message: String): Bump {
    val lines = message.trim().lines()
    val header = HEADER.find(lines.firstOrNull().orEmpty())
    val breaking = header?.groupValues?.get(3) == "!" ||
        lines.drop(1).any { it.startsWith("BREAKING CHANGE:") || it.startsWith("BREAKING-CHANGE:") }
    return when {
        breaking -> Bump.MAJOR
        header?.groupValues?.get(1) == "feat" -> Bump.MINOR
        else -> Bump.PATCH
    }
}

fun nextVersion(base: Version, messages: List<String>): Version {
    val bumps = messages.map(::bumpOf)
    val patches = bumps.count { it == Bump.PATCH }
    val feature = Bump.MINOR in bumps
    return when {
        Bump.MAJOR in bumps -> Version(base.major + 1, if (feature) 1 else 0, patches)
        feature -> Version(base.major, base.minor + 1, patches)
        else -> Version(base.major, base.minor, base.patch + patches)
    }
}
```

## buildSrc/src/main/kotlin/versioning/GitVersion.kt

```kotlin
package versioning

import org.gradle.api.GradleException
import org.gradle.api.provider.ProviderFactory

class AppVersion(val name: String, val code: Int)

fun ProviderFactory.appVersion(): AppVersion {
    fun git(vararg args: String): Pair<Int, String> {
        val output = exec {
            commandLine("git", *args)
            isIgnoreExitValue = true
        }
        return output.result.get().exitValue to output.standardOutput.asText.get().trim()
    }
    fun gitOrFail(vararg args: String): String {
        val (status, text) = git(*args)
        if (status != 0) throw GradleException("Version: git ${args.joinToString(" ")} failed; the build needs the git history")
        return text
    }

    if (gitOrFail("rev-parse", "--is-shallow-repository") == "true") {
        throw GradleException("Version: shallow clone; fetch the whole history and the tags (git fetch --unshallow --tags)")
    }
    val (status, tag) = git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*.[0-9]*.[0-9]*")
    val base = if (status == 0) Version.ofTag(tag) else null
    val range = if (base != null) "$tag..HEAD" else "HEAD"
    val messages = gitOrFail("log", "--no-merges", "--format=%B%x00", range)
        .split('\u0000').map { it.trim() }.filter { it.isNotEmpty() }
    val version = nextVersion(base ?: Version.ZERO, messages)
    val released = base != null && messages.isEmpty()
    return AppVersion(
        name = if (released) version.toString() else "$version-dev",
        code = gitOrFail("rev-list", "--count", "HEAD").toInt(),
    )
}
```

## app/build.gradle.kts

```kotlin
import versioning.appVersion

val appVersion = providers.appVersion()

android {
    defaultConfig {
        versionCode = appVersion.code
        versionName = appVersion.name
    }
}

// The version a release of this commit gets: the release workflow tags the commit with it.
tasks.register("releaseVersion") {
    val release = appVersion.name.removeSuffix("-dev")
    doLast { println(release) }
}
```

Debug builds with `versionNameSuffix = "-debug"` show e.g. `1.3.1-dev-debug`.

## Tests worth keeping (buildSrc/src/test/kotlin/versioning/CommitVersionTest.kt)

- fix, chore, docs from `1.2.3` → `1.2.6`
- feat, feat, fix → `1.3.1`; a single feat → `1.3.0`
- feat!, refactor!, feat, fix, fix → `2.1.2`; fix with `BREAKING CHANGE:` footer + docs → `2.0.1`
- "Update README" and "feature: x" → PATCH; a body that merely mentions BREAKING CHANGE mid-line is not breaking
- no commits → the base version
- `v1.1.99` parses; `1.1.99`, `v1.1`, `v1.1.99-rc1` do not

Run them with `cd buildSrc && ../gradlew test`.
