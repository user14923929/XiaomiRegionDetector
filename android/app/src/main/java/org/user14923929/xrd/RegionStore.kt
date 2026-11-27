package org.user14923929.xrd

import android.content.Context
import org.json.JSONObject

/** Loads the shared region database (core/regions.json) from assets. */
object RegionStore {
    fun load(context: Context): Map<String, String> {
        val text = context.assets.open("regions.json").bufferedReader().use { it.readText() }
        val json = JSONObject(text)
        return json.keys().asSequence().associateWith { json.getString(it) }
    }
}
