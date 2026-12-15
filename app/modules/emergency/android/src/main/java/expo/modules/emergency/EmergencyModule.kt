package expo.modules.emergency

import android.content.Intent
import android.net.Uri
import android.os.Build
import android.telephony.SmsManager
import expo.modules.kotlin.exception.CodedException
import expo.modules.kotlin.modules.Module
import expo.modules.kotlin.modules.ModuleDefinition

/**
 * Sends SMS and places phone calls without any user interaction.
 * Needs the SEND_SMS / CALL_PHONE runtime permissions (requested from JS).
 */
class EmergencyModule : Module() {
  private val context
    get() = appContext.reactContext ?: throw CodedException("ERR_NO_CONTEXT", "No React context", null)

  override fun definition() = ModuleDefinition {
    Name("Emergency")

    /** Sends a text message (split automatically if it is long). */
    AsyncFunction("sendSms") { phone: String, message: String ->
      val sms: SmsManager =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
          context.getSystemService(SmsManager::class.java)
        } else {
          @Suppress("DEPRECATION")
          SmsManager.getDefault()
        }
      val parts = sms.divideMessage(message)
      if (parts.size > 1) {
        sms.sendMultipartTextMessage(phone, null, parts, null, null)
      } else {
        sms.sendTextMessage(phone, null, message, null, null)
      }
      true
    }

    /** Starts a phone call directly (no dialer confirmation). */
    AsyncFunction("call") { phone: String ->
      val intent = Intent(Intent.ACTION_CALL, Uri.parse("tel:" + Uri.encode(phone)))
      intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
      context.startActivity(intent)
      true
    }
  }
}
