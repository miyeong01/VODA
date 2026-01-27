import axios from 'axios';

// Auth API는 /api prefix 없이 직접 /auth로 요청
const apiTarget = import.meta.env.VITE_API_TARGET;
const authApi = axios.create({
  baseURL: apiTarget || '',
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * 로그인 API
 * @param {Object} credentials - 로그인 정보
 * @param {string} credentials.email - 이메일
 * @param {string} credentials.password - 비밀번호
 * @returns {Promise<Object>} 로그인 응답 (accessToken, refreshToken, email, name)
 * @throws {Error} API 에러
 *
 * Error Codes:
 * - 400: 잘못된 요청입니다
 * - 401: 아이디 또는 비밀번호를 확인해주세요
 * - 404: 회원이 존재하지 않습니다. 회원가입을 해주세요
 * - 429: 요청이 너무 많습니다. 잠시 후 다시 시도해주세요
 * - 500: 서버 오류입니다
 * - 503: 서비스 불가 (서버 과부하, 유지보수 중)
 */
export const login = async ({ email, password }) => {
  try {
    const response = await authApi.post('/auth/login', {
      email,
      password,
    });
    return response.data;
  } catch (error) {
    if (error.response) {
      const { code, message } = error.response.data;
      const errorData = {
        code,
        message,
      };
      throw errorData;
    }
    throw error;
  }
};

/**
 * 회원가입 API
 * @param {Object} signupData - 회원가입 정보
 * @param {string} signupData.email - 이메일
 * @param {string} signupData.password - 비밀번호
 * @param {string} signupData.name - 이름
 * @param {string} signupData.phoneNumber - 전화번호
 * @param {boolean} signupData.serviceAgree - 서비스 이용약관 동의
 * @param {boolean} signupData.personalInfoAgree - 개인정보 처리방침 동의
 * @returns {Promise<Object>} 회원가입 응답 (accessToken, refreshToken, email, name)
 * @throws {Error} API 에러
 *
 * Error Codes:
 * - 400: 잘못된 요청입니다
 * - 409: 이미 사용 중인 이메일입니다
 * - 429: 요청이 너무 많습니다. 잠시 후 다시 시도해주세요
 * - 500: 서버 오류입니다
 * - 503: 서비스 불가 (서버 과부하, 유지보수 중)
 */
export const signup = async ({ email, password, name, phoneNumber, serviceAgree, personalInfoAgree }) => {
  try {
    const response = await authApi.post('/auth/signup', {
      email,
      password,
      name,
      phoneNumber,
      serviceAgree,
      personalInfoAgree,
    });
    return response.data;
  } catch (error) {
    if (error.response) {
      const { code, message } = error.response.data;
      const errorData = {
        code,
        message,
      };
      throw errorData;
    }
    throw error;
  }
};

/**
 * 이메일 중복 확인 API
 * @param {string} email - 확인할 이메일
 * @returns {Promise<Object>} 응답
 * @throws {Error} API 에러 (409: 이미 사용 중인 이메일)
 */
export const checkEmail = async (email) => {
  try {
    const response = await authApi.get('/auth/check-email', {
      params: { email },
    });
    return response.data;
  } catch (error) {
    if (error.response) {
      const { code, message } = error.response.data;
      const errorData = {
        code,
        message,
      };
      throw errorData;
    }
    throw error;
  }
};

/**
 * 토큰 재발급 API
 * @param {string} refreshToken - 리프레시 토큰
 * @returns {Promise<Object>} 재발급된 토큰 (accessToken, refreshToken)
 * @throws {Error} API 에러
 *
 * Error Codes:
 * - 400: 잘못된 요청입니다
 * - 401: 인증 정보가 유효하지 않습니다. 다시 로그인해주세요
 * - 429: 요청이 너무 많습니다. 잠시 후 다시 시도해주세요
 * - 500: 서버 오류입니다
 * - 503: 서비스 불가 (서버 과부하, 유지보수 중)
 */
export const refreshToken = async (refreshToken) => {
  try {
    const response = await authApi.post('/auth/refresh', {
      refreshToken,
    });
    return response.data;
  } catch (error) {
    if (error.response) {
      const { code, message } = error.response.data;
      const errorData = {
        code,
        message,
      };
      throw errorData;
    }
    throw error;
  }
};

/**
 * 로그아웃 API
 * @param {string} email - 로그아웃할 사용자 이메일
 * @returns {Promise<Object>} 로그아웃 응답
 * @throws {Error} API 에러
 *
 * Error Codes:
 * - 400: 잘못된 요청입니다
 * - 401: 정상적인 토큰 정보가 아닙니다
 * - 429: 요청이 너무 많습니다. 잠시 후 다시 시도해주세요
 * - 500: 서버 오류입니다
 * - 503: 서비스 불가 (서버 과부하, 유지보수 중)
 */
export const logout = async (email) => {
  try {
    const response = await authApi.post('/auth/logout', {
      email,
    });
    return response.data;
  } catch (error) {
    if (error.response) {
      const { code, message } = error.response.data;
      const errorData = {
        code,
        message,
      };
      throw errorData;
    }
    throw error;
  }
};
