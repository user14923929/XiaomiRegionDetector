package org.user14923929.xrd

import org.junit.Assert.assertEquals
import org.junit.Assert.fail
import org.junit.Test

class RegionDetectorTest {
    private val detector = RegionDetector(mapOf("MI" to "Global", "EU" to "EEA (Europe)", "IN" to "India"))

    @Test fun global() {
        val r = detector.detect("V14.0.5.0.TKLMIXM")
        assertEquals("MI", r.code)
        assertEquals("Global", r.region)
    }

    @Test fun hyperOsPrefix() = assertEquals("EU", detector.detect("OS1.0.5.0.UMLEUXM").code)

    @Test fun regionSlotOnly() = assertEquals("IN", detector.detect("V14.0.5.0.TMIINXM").code)

    @Test fun unknownRegion() {
        try { detector.detect("V14.0.5.0.TKLZZXM"); fail() }
        catch (e: DetectionError.UnknownRegion) { assertEquals("ZZ", e.code) }
    }

    @Test fun badFormat() {
        try { detector.detect("hello"); fail() }
        catch (e: DetectionError.BadFormat) { }
    }
}
