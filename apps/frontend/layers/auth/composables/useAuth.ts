import type { ILoginResponse, IUser, IUserRegister } from "../types/IUsers";

export const useAuth = () => {
  const { $apiData } = useNuxtApp();
  const toast = useCustomToast();

  const login = async (email: string, password: string) => {
    try {
      const tokenPair = await $apiData<ILoginResponse>("login/", {
        method: "POST",
        body: { email, password },
      });
      return await processToken(tokenPair);
    } catch (error) {
      // Error handled silently - caller should handle
    }
  };

  const register = async (userRegister: IUserRegister) => {
    try {
      const response = await $apiData<{ id?: number; email?: string }>("register/", {
        method: "POST",
        body: userRegister,
      });
      // Return a mock Response-like object for backward compatibility
      return { ok: true, data: response };
    } catch (error) {
      toast.add({
        title: "Erreur",
        description: "Une erreur est survenue lors de l'inscription.",
        color: "red",
      });
    }
  };

  const reset = async (email: string) => {
    try {
      const response = await $apiData<{ success?: boolean; message?: string }>("accounts/reset-password/", {
        method: "POST",
        body: { email },
      });
      // Return a mock Response-like object for backward compatibility
      return { ok: true, data: response };
    } catch (error) {
      // Error handled silently - caller should handle
    }
  };

  const resetConfirm = async (password: string, token: string) => {
    try {
      const response = await $apiData<{ success?: boolean; message?: string }>("reset-password/confirm/", {
        method: "POST",
        body: { password, token },
      });
      // Return a mock Response-like object for backward compatibility
      return { ok: true, data: response };
    } catch (error) {
      // Error handled silently - caller should handle
    }
  };

  const processToken = async (tokenPair: ILoginResponse) => {
    try {
      const user = await getUserInfo(tokenPair.access);
      return {
        tokenPair,
        user,
      };
    } catch (error) {
      // Error handled silently - caller should handle
    }

    return null;
  };

  const getUserInfo = async (token: string) => {
    try {
      // Use $fetch directly since we need to pass a custom token
      // (before the token is stored in the auth store)
      const user = await $fetch<IUser>("/api/profile/", {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });
      return user;
    } catch (error) {
      throw new Error("An error occurred. Please try again later.");
    }
  };

  const logout = async () => {
    try {
      await $apiData<void>("logout/", { method: "POST" });
    } catch (error) {
      // Logout errors are handled silently
    }
  };

  return {
    login,
    logout,
    register,
    reset,
    resetConfirm,
    getUserInfo,
  };
};
