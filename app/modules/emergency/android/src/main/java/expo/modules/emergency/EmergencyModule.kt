package expo.modules.emergency

import android.Manifest
import android.annotation.SuppressLint
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.telecom.PhoneAccountHandle
import android.telecom.TelecomManager
import android.telephony.SmsManager
import android.telephony.SubscriptionManager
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
      val sms = smsManager()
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
      simForCalls()?.let { intent.putExtra(TelecomManager.EXTRA_PHONE_ACCOUNT_HANDLE, it) }
      context.startActivity(intent)
      true
    }
  }

  private fun canReadSims() =
    context.checkSelfPermission(Manifest.permission.READ_PHONE_STATE) == PackageManager.PERMISSION_GRANTED

  /**
   * Dual-SIM phones set to "ask every time" have no default SMS SIM and the message would be
   * lost: use the first active SIM then.
   */
  @SuppressLint("MissingPermission")
  private fun smsManager(): SmsManager {
    var subId = SubscriptionManager.getDefaultSmsSubscriptionId()
    if (subId == SubscriptionManager.INVALID_SUBSCRIPTION_ID && canReadSims()) {
      subId = context.getSystemService(SubscriptionManager::class.java)
        ?.activeSubscriptionInfoList?.firstOrNull()?.subscriptionId ?: subId
    }
    val known = subId != SubscriptionManager.INVALID_SUBSCRIPTION_ID
    return if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
      val default = context.getSystemService(SmsManager::class.java)
      if (known) default.createForSubscriptionId(subId) else default
    } else {
      @Suppress("DEPRECATION")
      if (known) SmsManager.getSmsManagerForSubscriptionId(subId) else SmsManager.getDefault()
    }
  }

  /**
   * SIM to call with when the user set no default one; without it Android opens a
   * "choose a SIM" window that a blind user cannot see. Null = let Android use its default.
   */
  @SuppressLint("MissingPermission")
  private fun simForCalls(): PhoneAccountHandle? {
    if (!canReadSims()) return null
    return try {
      val telecom = context.getSystemService(TelecomManager::class.java) ?: return null
      if (telecom.getDefaultOutgoingPhoneAccount("tel") != null) null
      else telecom.callCapablePhoneAccounts.firstOrNull()
    } catch (e: SecurityException) {
      null
    }
  }
}
