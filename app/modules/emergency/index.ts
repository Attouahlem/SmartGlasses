import { requireOptionalNativeModule } from 'expo';
import { PermissionsAndroid, Platform } from 'react-native';

type EmergencyNative = {
  sendSms(phone: string, message: string): Promise<boolean>;
  call(phone: string): Promise<boolean>;
};

// Optional so the app still opens in Expo Go / on the web (features are then disabled).
const Native = requireOptionalNativeModule<EmergencyNative>('Emergency');

export const emergencyAvailable = Platform.OS === 'android' && Native != null;

/** Asks for SMS + call permissions once (call at startup). */
export async function requestEmergencyPermissions(): Promise<boolean> {
  if (!emergencyAvailable) return false;
  const res = await PermissionsAndroid.requestMultiple([
    PermissionsAndroid.PERMISSIONS.SEND_SMS,
    PermissionsAndroid.PERMISSIONS.CALL_PHONE,
    // Same "Phone" group as CALL_PHONE (no extra dialog); optional, only used to pick a SIM.
    PermissionsAndroid.PERMISSIONS.READ_PHONE_STATE,
  ]);
  return (
    res[PermissionsAndroid.PERMISSIONS.SEND_SMS] === PermissionsAndroid.RESULTS.GRANTED &&
    res[PermissionsAndroid.PERMISSIONS.CALL_PHONE] === PermissionsAndroid.RESULTS.GRANTED
  );
}

async function has(p: (typeof PermissionsAndroid.PERMISSIONS)[keyof typeof PermissionsAndroid.PERMISSIONS]) {
  return PermissionsAndroid.check(p);
}

export async function sendSms(phone: string, message: string): Promise<boolean> {
  if (!emergencyAvailable || !phone) return false;
  if (!(await has(PermissionsAndroid.PERMISSIONS.SEND_SMS))) return false;
  try {
    return await Native!.sendSms(phone, message);
  } catch {
    return false;
  }
}

export async function callPhone(phone: string): Promise<boolean> {
  if (!emergencyAvailable || !phone) return false;
  if (!(await has(PermissionsAndroid.PERMISSIONS.CALL_PHONE))) return false;
  try {
    return await Native!.call(phone);
  } catch {
    return false;
  }
}
