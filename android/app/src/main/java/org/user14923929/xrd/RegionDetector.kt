package org.user14923929.xrd

/** Result of a successful detection. */
data class Detection(val build: String, val code: String, val region: String)

sealed class DetectionError : Exception() {
    object BadFormat : DetectionError()
    data class UnknownRegion(val code: String) : DetectionError()
}

/**
 * Parses Xiaomi build numbers such as `V14.0.5.0.TKLMIXM` or `OS1.0.5.0.UMLMIXM`.
 * The tail is: Android letter (1) + device code (2) + region code (2) + operator (2).
 */
class RegionDetector(private val regions: Map<String, String>) {

    private val buildRegex = Regex("^(?:V|OS)\\d+(?:\\.\\d+)+\\.[A-Z]{3}([A-Z]{2})[A-Z]{2}$")

    /** Returns a detection or throws [DetectionError]. */
    fun detect(input: String): Detection {
        val build = input.trim().uppercase()
        val code = buildRegex.matchEntire(build)?.groupValues?.get(1)
            ?: throw DetectionError.BadFormat
        val region = regions[code] ?: throw DetectionError.UnknownRegion(code)
        return Detection(build, code, region)
    }
}
