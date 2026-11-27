package org.user14923929.xrd

import android.app.Activity
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.view.View
import android.widget.Button
import android.widget.EditText
import android.widget.TextView

class MainActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        // Manufacturer gate: the only check, case-insensitive.
        if (!Build.MANUFACTURER.equals("Xiaomi", ignoreCase = true)) {
            startActivity(Intent(this, UnsupportedActivity::class.java))
            finish()
            return
        }

        setContentView(R.layout.activity_main)

        val detector = RegionDetector(RegionStore.load(this))
        val input = findViewById<EditText>(R.id.buildInput)
        val errorText = findViewById<TextView>(R.id.errorText)
        val resultBox = findViewById<View>(R.id.resultBox)
        val regionText = findViewById<TextView>(R.id.regionText)
        val codeText = findViewById<TextView>(R.id.codeText)

        fun run(build: String) {
            errorText.visibility = View.GONE
            resultBox.visibility = View.GONE
            try {
                val result = detector.detect(build)
                input.setText(result.build)
                regionText.text = result.region
                codeText.text = result.code
                resultBox.visibility = View.VISIBLE
            } catch (e: DetectionError) {
                errorText.text = when (e) {
                    is DetectionError.BadFormat -> getString(R.string.err_format)
                    is DetectionError.UnknownRegion -> getString(R.string.err_unknown, e.code)
                }
                errorText.visibility = View.VISIBLE
            }
        }

        // Pre-fill with the device's own build number (ro.build.version.incremental).
        input.setText(Build.VERSION.INCREMENTAL)
        run(Build.VERSION.INCREMENTAL)

        findViewById<Button>(R.id.detectButton).setOnClickListener { run(input.text.toString()) }
    }
}
