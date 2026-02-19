import { Capacitor } from '@capacitor/core';

type Platform = 'web' | 'ios' | 'android';

interface PlatformInfo {
  platform: Platform;
  isNative: boolean;
  isWeb: boolean;
  isIOS: boolean;
  isAndroid: boolean;
}

export const usePlatform = () => {
  const platform = useState<Platform>('platform', () => {
    return Capacitor.getPlatform() as Platform;
  });

  const isNative = computed(() => Capacitor.isNativePlatform());
  const isWeb = computed(() => platform.value === 'web');
  const isIOS = computed(() => platform.value === 'ios');
  const isAndroid = computed(() => platform.value === 'android');

  const getPlatformInfo = (): PlatformInfo => {
    return {
      platform: platform.value,
      isNative: isNative.value,
      isWeb: isWeb.value,
      isIOS: isIOS.value,
      isAndroid: isAndroid.value,
    };
  };

  return {
    platform,
    isNative,
    isWeb,
    isIOS,
    isAndroid,
    getPlatformInfo,
  };
};
