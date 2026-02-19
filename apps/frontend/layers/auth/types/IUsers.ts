export interface IUser {
  email: string;
  profile: IProfile | null;
  hospitals: IHospital[];
}

export interface IUserRegister {
  email: string;
  password: string;
  profile: IProfile;
}

export interface IProfile {
  first_name: string;
  last_name: string;
  phone_number?: string;
}

export interface IHospital {
  id: string;
  name: string;
  city: string;
  country: string;
  phone_number: string;
  email: string | null;
  created_at: Date | null;
  updated_at: Date | null;
}

export interface ILoginCredentials {
  email: string;
  password: string;
}

export interface ILoginResponse {
  access: string;
  refresh: string;
}

export interface IUserLogin {
  email: string;
  password: string;
}

export interface ILoginResponse {
  access: string;
  refresh: string;
}
