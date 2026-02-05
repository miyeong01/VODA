import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { Eye, EyeOff, CheckCircle } from 'lucide-react';
import './SignUp.css';
import blue from '../../assets/blue.jpg';
import vodaLogo from '../../assets/voda-logo.png';
import { useSignup, useAuthStore, checkEmail } from '../../features/auth';

const Signup = () => {
  const navigate = useNavigate();
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  // API 훅 추가
  const { mutate: signupMutate, isPending } = useSignup();
  const { setAuth } = useAuthStore();

  // 폼 데이터 상태 관리
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: '',
    name: '',
    phone: '',
  });

  const [errors, setErrors] = useState({});
  const [apiError, setApiError] = useState('');
  const [agreements, setAgreements] = useState({
    terms: false,
    privacy: false,
    all: false,
  });

  const [isEmailVerified, setIsEmailVerified] = useState(false);
  const [isChecking, setIsChecking] = useState(false);

  // 이메일 유효성 검사 함수
  const validateEmail = (email) => {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({ ...formData, [name]: value });

    if (name === 'email') {
      setIsEmailVerified(false);
    }
  };

  const handleDuplicateCheck = async () => {
    if (!formData.email || !validateEmail(formData.email)) {
      setErrors(prev => ({ ...prev, email: "올바른 이메일 형식이 아닙니다." }));
      return;
    }

    setIsChecking(true);

    try {
      await checkEmail(formData.email);
      // 성공: 사용 가능한 이메일
      setErrors(prev => ({ ...prev, email: "" }));
      setIsEmailVerified(true);
      alert("사용 가능한 이메일입니다.");
    } catch (error) {
      // 에러: 이미 사용 중인 이메일
      if (error.code === 409) {
        setErrors(prev => ({ ...prev, email: "이미 사용 중인 이메일입니다." }));
      } else {
        setErrors(prev => ({ ...prev, email: "이메일 확인 중 오류가 발생했습니다." }));
      }
      setIsEmailVerified(false);
    } finally {
      setIsChecking(false);
    }
  };

  const handleCheck = (name) => {
    if (name === 'all') {
      const nextAll = !agreements.all;
      setAgreements({ terms: nextAll, privacy: nextAll, all: nextAll });
    } else {
      const nextAgreements = { ...agreements, [name]: !agreements[name] };
      nextAgreements.all = nextAgreements.terms && nextAgreements.privacy;
      setAgreements(nextAgreements);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    setErrors({});
    setApiError('');

    // 순서대로 검증하여 첫 번째 에러만 표시
    if (!formData.email) {
      setErrors({ email: "이메일을 입력해주세요." });
      return;
    }

    if (!validateEmail(formData.email)) {
      setErrors({ email: "올바른 이메일 형식이 아닙니다." });
      return;
    }

    if (!isEmailVerified) {
      setErrors({ email: "이메일 중복 확인이 필요합니다." });
      return;
    }

    if (!formData.password) {
      setErrors({ password: "비밀번호를 입력해주세요." });
      return;
    }

    if (formData.password.length < 8 || formData.password.length > 16) {
      setErrors({ password: "비밀번호는 8자 이상 16자 이하여야 합니다." });
      return;
    }

    if (!/^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,16}$/.test(formData.password)) {
      setErrors({ password: "영문, 숫자, 특수문자(@$!%*#?&)를 모두 포함해야 합니다." });
      return;
    }

    if (!formData.confirmPassword || formData.password !== formData.confirmPassword) {
      setErrors({ confirmPassword: "비밀번호가 일치하지 않습니다." });
      return;
    }

    if (!formData.name) {
      setErrors({ name: "이름을 입력해주세요." });
      return;
    }

    if (!formData.phone) {
      setErrors({ phone: "전화번호를 입력해주세요." });
      return;
    }

    if (!agreements.terms || !agreements.privacy) {
      setErrors({ agreements: "필수 약관에 동의해주세요." });
      return;
    }

    // 모든 검증 통과 시 회원가입 API 호출
    signupMutate(
      {
        email: formData.email,
        password: formData.password,
        name: formData.name,
        phoneNumber: formData.phone,
        serviceAgree: agreements.terms,
        personalInfoAgree: agreements.privacy,
      },
      {
        onSuccess: (response) => {
          // 회원가입 성공 시 토큰과 사용자 정보 저장
          setAuth(response.data);
          navigate("/dashboard");
        },
        onError: (error) => {
          // API 에러 처리
          if (error.code === 400) {
            setApiError("잘못된 요청입니다.");
          } else if (error.code === 409) {
            setApiError("이미 사용 중인 이메일입니다.");
          } else if (error.code === 429) {
            setApiError("요청이 너무 많습니다. 잠시 후 다시 시도해주세요.");
          } else if (error.code === 500) {
            setApiError("서버 오류입니다.");
          } else if (error.code === 503) {
            setApiError("서비스 불가 (서버 과부하, 유지보수 중)");
          } else {
            setApiError(error.message || "회원가입에 실패했습니다.");
          }
        },
      }
    );
  };

  return (
    <div className="signup-page page-wrapper">
      <div className="main-container">
        <div className="image-section">
          <div className="inner-image-box">
            <img src={blue} alt="Background" />
          </div>
        </div>

        <div className="form-section">
          <header className="logo-area">
            <img src={vodaLogo} alt="VODA" className="logo-image" />
          </header>

          <div className="form-header">
            <h1>회원가입</h1>
            <p>서비스 이용을 위해 정보를 입력해 주세요.</p>
          </div>

          <form className="signup-form" onSubmit={handleSubmit} noValidate>
            <div className={`input-group ${errors.email ? 'error' : ''}`}>
              <label className="floating-label">Email</label>
              <div className="email-input-wrapper">
                <input
                  name="email"
                  type="email"
                  className="input-field"
                  onChange={handleChange}
                  value={formData.email}
                  placeholder="example@dabo.com"
                />
                <button
                  type="button"
                  className={`duplicate-check-btn ${isEmailVerified ? 'verified' : ''}`}
                  onClick={handleDuplicateCheck}
                  disabled={isChecking}
                >
                  {isChecking ? "확인 중" : isEmailVerified ? <CheckCircle size={16} /> : "중복확인"}
                </button>
              </div>
              {errors.email && <span className="error-text">{errors.email}</span>}
            </div>

            <div className={`input-group ${errors.password ? 'error' : ''}`}>
              <label className="floating-label">비밀번호</label>
              <div className="password-wrapper">
                <input name="password" type={showPassword ? "text" : "password"} className="input-field" onChange={handleChange} placeholder="영문, 숫자, 특수문자 포함 8-16자" />
                <button type="button" className="toggle-password" onClick={() => setShowPassword(!showPassword)}>
                  {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                </button>
              </div>
              {errors.password && <span className="error-text">{errors.password}</span>}
            </div>

            <div className={`input-group ${errors.confirmPassword ? 'error' : ''}`}>
              <label className="floating-label">비밀번호 확인</label>
              <div className="password-wrapper">
                <input name="confirmPassword" type={showConfirmPassword ? "text" : "password"} className="input-field" onChange={handleChange} placeholder="비밀번호 확인" />
                <button type="button" className="toggle-password" onClick={() => setShowConfirmPassword(!showConfirmPassword)}>
                  {showConfirmPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                </button>
              </div>
              {errors.confirmPassword && <span className="error-text">{errors.confirmPassword}</span>}
            </div>

            <div className="row-group">
              <div className={`input-group ${errors.name ? 'error' : ''}`}>
                <label className="floating-label">이름</label>
                <input name="name" type="text" className="input-field" onChange={handleChange} placeholder="이름" />
                {errors.name && <span className="error-text">{errors.name}</span>}
              </div>
              <div className={`input-group ${errors.phone ? 'error' : ''}`}>
                <label className="floating-label">전화번호</label>
                <input name="phone" type="text" className="input-field" onChange={handleChange} placeholder="전화번호" />
                {errors.phone && <span className="error-text">{errors.phone}</span>}
              </div>
            </div>

            <div className={`agreement-section ${errors.agreements ? 'error' : ''}`}>
              <div className="agreement-item">
                <input type="checkbox" checked={agreements.terms} onChange={() => handleCheck('terms')} />
                <label>(필수) 서비스 이용약관 동의 *</label>
              </div>
              <div className="agreement-item">
                <input type="checkbox" checked={agreements.privacy} onChange={() => handleCheck('privacy')} />
                <label>(필수) 개인정보 처리방침 동의 *</label>
              </div>
              <div className="agreement-item all">
                <input type="checkbox" checked={agreements.all} onChange={() => handleCheck('all')} />
                <label>전체 약관동의</label>
              </div>
              {errors.agreements && <span className="error-text">{errors.agreements}</span>}
            </div>

            {apiError && (
              <div className="error-text" style={{ marginBottom: '16px', textAlign: 'center' }}>
                {apiError}
              </div>
            )}

            <button type="submit" className="submit-btn" disabled={isPending}>
              {isPending ? '회원가입 중...' : '회원가입'}
            </button>
            <div className="form-footer">
              이미 계정이 있으신가요? <Link to="/login">로그인</Link>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default Signup;