package org.xrd.app

import android.app.Activity
import android.os.Bundle
import android.widget.Button

class UnsupportedActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_unsupported)
        findViewById<Button>(R.id.closeButton).setOnClickListener { finish() }
    }
}
