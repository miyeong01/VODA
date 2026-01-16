![](https://velog.velcdn.com/images/rhfo0509/post/a102e59d-28ef-4405-aa37-e19f2d2edc8e/image.png)

## 1. 들어가며

RDB에서는 무엇보다도 테이블간의 관계가 가장 중요하다.그러나 MyBatis에서는 FK로 조인하지만, JPA는 방식이 다르다. 이 방식의 차이를 구분하면서 어떻게 객체간의 연관관계를 설정하는지 알아보고, 나아가 페이징과 자동 감시를 세팅하는 법도 파악해보자.

## 2. 연관관계 매핑

연관관계 매핑 시 MyBatis는 테이블에 FK가 있으면 자바 객체에도 똑같이 `Long TeamId` 같은 필드를 마들고 조인하면 끝이었다.

하지만 JPA는 객체 지향 모델링을 추가하기 때문에 `Team team`이라는 객체 자체를 필드로 가져야 한다.

이 점을 염두해 두고, 총 3가지 연관 관계에 대해 알아보자.

### ① `N:1` (`@ManyToOne`)

가장 많이 쓰는 방식이다.

> "여러 Member는 하나의 Team에 소속된다."

```java
@Entity
public class Member {
	@id @GeneratedValue
    private Long id;
    private String name
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "team_id")
    private Team team;
```

DB 관점에서는 `Member` 테이블이 `team_id`(FK)를 가진다. 그리고 JPA는 FK를 가진 쪽이 Owner의 역할을 한다.

여기서 생소한 게 하나 있다. 바로
`fetch = FetchType.LAZY`
인데, 이를 이해하기 위해 즉시 로딩과 지연 로딩의 차이에 대해 알아볼 필요가 있다.

#### 즉시 로딩(EAGER)
`Member`를 조회하면 JPA가 연관된 `Team` 정보까지 한꺼번에 다 가져온다. 그런데 회원 이름만 조회하고 싶은 경우에도 굳이 필요 없는 팀 정보까지 전부 가져오게 되니... 쿼리가 무거워지고 특히 연관된 게 많으면 수 차례 조인하게 되는 참사가 발생하게 된다.
따라서 실무에서는 이 방식을 **사용하지 않는다**.

#### 지연 로딩(LAZY)
`Member`를 조회하면 딱 `Member`만 가져오고, `Team` 자리는 가짜 객체인 Proxy로 채워준다. 이렇게 하면 나중에 실제로 팀 정보를 얻고 싶을 때(ex) `member.getTeam().getName()`)만 별도의 쿼리가 날아가서 데이터를 가져올 수 있게 된다.

>`@OneToMany`는 기본값이 LAZY라서 별도로 세팅 안해줘도 되는데 `@ManyToOne`, `@OneToOne`은 기본값이 EAGER다. 따라서 꼭 바꿔주도록 하자!

### ② `1:N` (`@OneToMany`)

팀 입장에서 소속된 회원 목록을 보고 싶을 수 있다. 이 때는 `List`를 사용하면 된다.

```java
@Entity
public class Team {
	@Id @GeneratedValue
    private Long Id;
    
    @OneToMany(mappedBy = "team")
    private List<Member> members = new ArrayList<>();
```

여기서 알아둬야 할 게,
`mappedBy` 옵션이다. 이 옵션이 뭘 의미하는 걸까?
아까 전에 JPA에서 Owner는 多가 되는 쪽, 즉 Member에 해당하고 말한 바 있다. 따라서 Team의 입장에서는 본인이 Owner가 아니라고 언급을 반드시 해줘야 한다.

그것이 바로 `mappedBy` 옵션이고, 이를 통해 팀의 입장에서는 반드시 멤버 조회만 할 수 있게 된다. 이를 통해 멤버에서만 생성, 삭제 등의 역할을 맡음으로써 쓸데없이 쿼리가 두 번 날라가는 문제를 해결할 수 있다.

### ③ `1:1` (`@OneToOne`)

1:1 관계에서 생각해봐야 할 점은 바로 **FK를 어디에 두어야 할까?**이다. 어디에 둬도 문제가 없지만, 보통 더 자주 조회하는 테이블에 FK를 둔다.

`User`와 `Profile`로 생각해보자.
사용자를 보면서 **이 사용자의 프로필이 뭘까?** 를 생각하는 경우가 많을까, 프로필을 보면서 **이 프로필의 사용자가 누굴까?** 를 생각하는 경우가 많을까?
전자가 압도적으로 많을 것이다. 그러므로 `User`에 FK를 둔다.

엔티티를 작성할 때는 `N:1`, `1:N`과 동일하다고 보면 된다.
`User` 엔티티는 `@OneToOne`, `@JoinColumn`을,
`Profile` 엔티티는 `@OneToOne(mappedBy = "profile")을 작성하고,
양측 다 fetch 옵션에 지연 로딩 설정을 해주면 된다.

### ④ 그럼 `M:N`은...?

실제로 `@ManyToMany`라는 게 있지만, 실무에서는보통 사용하지 않는다.
자동으로 연결 테이블을 만들어 준다는 장점이 있지만, 단순히 양 테이블의 PK 정보만 있기 때문에 "언제 연결됐는지", "상태는 어떤지"에 같은 추가 데이터를 넣을 수 없다.

따라서 [1:N] - [중간 엔티티] - [N:1]로 직접 풀어서 만드는 방식을 많이 사용한다.

## 3. JPA Auditing (자동 감시)

DB 테이블 만들 때 보통 `created_at`, `updated_at` 컬럼을 많이 사용한다. 이를 쉽게 넣을 수 있는 게 바로 `@EnableJpaAuditing` 어노테이션이다. 세팅 방법은 다음과 같다.

### ① 메인 클래스에게 자동 감시 기능 킨다고 알려주기

```java
@EnableJpaAuditing
@SpringBootApplication
public class MyApplication {
    public static void main(String[] args) {
        SpringApplication.run(MyApplication.class, args);
    }
}
```

### ② 공통 부모 클래스 만들기 (`BaseEntity`)

```java
@Getter
@MappedSuperclass
@EntityListeners(AuditingEntityListener.class)
public abstract class BaseTimeEntity {

    @CreatedDate
    @Column(updatable = false)
    private LocalDateTime createdAt;

    @LastModifiedDate
    private LocalDateTime updatedAt;
}
```

| 어노테이션 | 설명 |
| --- | --- |
| **@MappedSuperclass** | JPA 엔티티 클래스들이 해당 추상 클래스를 상속할 경우 createDate, modifiedDate를 컬럼으로 인식 |
| **@EntityListeners** | 해당 클래스에 Auditing 기능을 포함 | 
| **@CreatedDate** | 엔티티가 생성되어 저장될 때 시간이 자동 저장 |
| **@LastModifiedDate** | 조회한 엔티티의 값을 변경할 때 시간이 자동 저장 |

### ③ 실제 엔티티에 상속받기

```java
@Entity
public class Member extends BaseTimeEntity {
    @Id @GeneratedValue
    private Long id;
    
    private String name;
    
    // 이제 createdAt, updatedAt은 안 적어도 자동으로 생긴다!
}
```

## 4. Paging (페이징)

MyBatis에서는 페이징 처리할 때 직접 계산을 해서 쿼리를 짜야했다. offset 계산하고... limit, count 쿼리 작성하고... 불편했다.

Spring Data JPA는 인터페이스 두 개면 충분하다.

### 요청할 때 : Pageable

JPA에서는 페이징 정보를 담기 위해 Pageable이라는 인터페이스를 사용한다. 요청할 때는 PageRequest라는 구현체를 이용해 "몇 페이지, 몇 개씩, 정렬 어떻게" 할지 설정만 해서 넘겨주면 된다.

코드는... 그냥 메서드 파라미터에 Pageable만 추가하면 끝이다!

### 응답할 때 : Page / Slice

Page는 일반 게시판 형태인 경우, Slice는 SNS 같이 무한 스크롤을 구현할 때 사용한다.

Slice는 요청한 개수보다 +1개 더 조회한다는 특징이 있다. 그래서 10개를 요청했는데 11개가 조회되면, 다음 페이지가 있구나 하고 판단하고 마지막 1개는 버리고 10개만 반환한다. 이를 통해 무한 스크롤을 내부적으로 구현할 수 있게 되는 것이다...!

### 전체 로직

만약 Slice로 반환하려면 Page를 Slice로 바꾸기만 하면 끝이다.

#### ① Repository

```java
public interface MemberRepository extends JpaRepository<Member, Long> {
    
    // 알아서 페이징 쿼리 실행한다.
    // Slice로 선언하면 JPA가 count 쿼리 안날리고, limit + 1 전략을 쓴다.
    Page<Member> findAll(Pageable pageable);
}
```

#### ② Service

```java
@Service
@RequiredArgsConstructor
public class MemberService {

    private final MemberRepository memberRepository;

    public Page<MemberDto> getMembers(Pageable pageable) {
        Page<Member> entityPage = memberRepository.findAll(pageable);

        Page<MemberDto> dtoPage = entityPage.map(member -> new MemberDto(member));

        return dtoPage;
    }
}
```

#### ③ Repository

```java
@RestController
@RequiredArgsConstructor
public class MemberController {

    private final MemberService memberService;

    // ex) /api/members?page=0&size=10&sort=id,desc
    @GetMapping("/api/members")
    public Page<MemberDto> list(
            // 파라미터가 없을 때 적용할 기본 설정
            @PageableDefault(size = 10, sort = "id", direction = Sort.Direction.DESC) Pageable pageable
    ) {
        return memberService.getMemberList(pageable);
    }
}
```

## 5. 마치며

지금까지 연관관계 및 auditing, 그리고 paging과 slice에 대해서 알아봤다. 느낀 점은 확실히 JPA를 잘 쓰면 비즈니스 로직에 집중할 수 있고 유지보수하기 확실히 쉽겠다는 점이었다. 이번 프로젝트에서도 JPA를 사용해보면서 그 장점을 한번 느껴보고 싶다...!