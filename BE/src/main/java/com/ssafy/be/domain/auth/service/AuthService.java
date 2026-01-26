package com.ssafy.be.domain.auth.service;

import com.ssafy.be.domain.auth.dto.request.LoginRequest;
import com.ssafy.be.domain.auth.dto.request.SignupRequest;
import com.ssafy.be.domain.auth.dto.request.TokenRefreshRequest;
import com.ssafy.be.domain.auth.dto.response.SignupResponse;
import com.ssafy.be.domain.auth.dto.response.TokenRefreshResponse;
import com.ssafy.be.domain.user.entity.User;
import com.ssafy.be.domain.auth.exception.EmailDuplicateException;
import com.ssafy.be.domain.auth.exception.InvalidTokenException;
import com.ssafy.be.domain.auth.exception.PasswordMismatchException;
import com.ssafy.be.domain.auth.exception.UserNotFoundException;
import com.ssafy.be.domain.user.repository.UserRepository;
import com.ssafy.be.global.error.exception.NotFoundGroupException;
import com.ssafy.be.global.jwt.JwtTokenProvider;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class AuthService {

  private final UserRepository userRepository;
  private final BCryptPasswordEncoder passwordEncoder;
  private final JwtTokenProvider jwtTokenProvider;

  /**
   * 점주 회원가입을 처리합니다.
   * <p>
   * 이메일 중복 여부를 확인하고, 비밀번호를 암호화하여 DB에 저장합니다.
   * </p>
   * @param request 회원가입 요청 정보가 담긴 DTO (이메일, 비밀번호, 이름 등)
   * @return 생성된 회원의 고유 ID (userId)
   * @throws EmailDuplicateException 이미 존재하는 이메일로 가입을 시도할 경우 발생 (409 Conflict)
   */
  @Transactional
  public SignupResponse signup(SignupRequest request) {
    // 1. 중복 이메일 검증
    if (userRepository.existsByEmail(request.getEmail())) {
      throw new EmailDuplicateException();
    }

    // 2. 비밀번호 암호화
    String encodedPassword = passwordEncoder.encode(request.getPassword());

    // 3. Entity 변환 후 저장
    User user = User.create(
        request.getEmail(),
        encodedPassword,
        request.getName(),
        request.getPhoneNumber(),
        request.isServiceAgree(),
        request.isPersonalInfoAgree()
    );
    User savedUser = userRepository.save(user);

    String accessToken = jwtTokenProvider.createAccessToken(savedUser.getUserId());
    String refreshToken = jwtTokenProvider.createRefreshToken(savedUser.getUserId());

    savedUser.updateRefreshToken(refreshToken);

    return SignupResponse.of(savedUser, accessToken, refreshToken);
  }

  /**
   * 점주 로그인을 처리합니다.
   * <p>
   * 이메일 존재 여부와 비밀번호 일치 여부를 검증하고, 인증 토큰(Access/Refresh)을 발급합니다.
   * </p>
   *
   * @param request 로그인 요청 정보가 담긴 DTO (이메일, 비밀번호)
   * @return 로그인 성공 시 발급된 토큰 및 회원 정보 (SignupResponse)
   * @throws NotFoundGroupException 가입되지 않은 이메일로 요청할 경우 발생 (404 Not Found)
   * @throws PasswordMismatchException     비밀번호가 일치하지 않을 경우 발생 (401 Unauthorized)
   */
  @Transactional
  public SignupResponse login(LoginRequest request) {
    // 1. 이메일로 사용자 찾기
    User user = userRepository.findByEmail(request.getEmail())
        .orElseThrow(UserNotFoundException::new);

    // 2. 비밀번호 검증
    if (!passwordEncoder.matches(request.getPassword(), user.getPassword())) {
      throw new PasswordMismatchException();
    }

    // 3. 토큰 생성 (더미)
    String accessToken = jwtTokenProvider.createAccessToken(user.getUserId());
    String refreshToken = jwtTokenProvider.createRefreshToken(user.getUserId());

    user.updateRefreshToken(refreshToken);

    // 4. 응답 반환
    return SignupResponse.of(user, accessToken, refreshToken);
  }

  /**
   * 로그아웃을 처리합니다.
   * <p>
   * DB에 저장된 사용자의 리프레시 토큰을 삭제(null 처리)하여,
   * 이후 해당 토큰을 이용한 액세스 토큰 재발급을 차단합니다.
   * </p>
   *
   * @param email 로그아웃을 요청한 사용자의 이메일
   * @throws UserNotFoundException 해당 이메일로 가입된 회원을 찾을 수 없는 경우 (404 Not Found)
   */
  @Transactional
  public void logout(String email) {
    // 1. 유저 찾기
    User user = userRepository.findByEmail(email)
        .orElseThrow(UserNotFoundException::new);

    // 2. 리프레시 토큰 삭제 (null로 초기화)
    user.updateRefreshToken(null);
  }

  /**
   * 이메일 중복 여부를 검사합니다.
   * <p>
   * 입력된 이메일이 이미 가입되어 있다면 예외를 발생시키고,
   * 가입 가능한 이메일이라면 아무 동작도 수행하지 않습니다.
   * </p>
   *
   * @param email 검사할 이메일 주소
   * @throws EmailDuplicateException 이미 존재하는 이메일일 경우 (409 Conflict)
   */
  @Transactional(readOnly = true)
  public void checkEmail(String email) {
    if (userRepository.existsByEmail(email)) {
      throw new EmailDuplicateException();
    }
  }

  /**
   * 토큰 재발급(Refresh)을 처리합니다.
   * <p>
   * 클라이언트가 보낸 리프레시 토큰을 검증하고, 유효한 경우
   * 새로운 액세스 토큰과 리프레시 토큰을 발급하여 반환합니다.
   * </p>
   *
   * @param request 기존 리프레시 토큰이 담긴 요청 DTO
   * @return 새로 발급된 액세스 토큰과 리프레시 토큰
   * @throws InvalidTokenException 토큰이 유효하지 않거나 DB 정보와 일치하지 않을 경우 (401 Unauthorized)
   */
  @Transactional
  public TokenRefreshResponse reissue(TokenRefreshRequest request) {

    // 1. 토큰 자체의 유효성 검사
    String refreshToken = request.getRefreshToken();
    jwtTokenProvider.validateToken(refreshToken);

    // 2. DB에 있는 토큰인지 검증 (RTR)
    User user = userRepository.findByRefreshToken(request.getRefreshToken())
        .orElseThrow(InvalidTokenException::new);

    // 3. 새 토큰 생성 및 저장
    String newAccessToken = jwtTokenProvider.createAccessToken(user.getUserId());
    String newRefreshToken = jwtTokenProvider.createRefreshToken(user.getUserId());
    user.updateRefreshToken(newRefreshToken);

    // 4. 응답 반환
    return TokenRefreshResponse.of(newAccessToken, newRefreshToken);
  }
}
