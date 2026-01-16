![](https://velog.velcdn.com/images/rhfo0509/post/c91148c9-87e0-471f-bad6-1862c6698f14/image.png)
## 1. 들어가며

지난 포스트에서는 JPA의 개념에 대해 알아보았다. 이론을 알아봤으니 이제는 JPA를 실제로 어떻게 사용하는지 살펴볼 필요가 있다.

보통 `EntityManager`를 직접 주입받아 엔티티의 상태를 관리하고, 필요한 시점에 커밋을 해야하는 순수 JPA 방식보다는 이를 훨씬 편리하게 감싸둔 Spring Data JPA를 주로 사용한다.

이번 포스트에서는 이 Spring Data JPA를 어떻게 사용할지에 대해 정리해보려고 한다.

## 2. Spring Data JPA

### Spring Data

비즈니스 로직에 더 집중할 수 있게 데이터베이스 사용 기능을 클래스 레벨에서 추상화한 방식으로, 스프링 데이터가 제공하는 인터페이스로 CRUD를 포함한 여러 메서드를 사용할 수 있다.

특징은 `save()`, `findAll()` 같은 공통 기능이 추상화되어 있다는 점이다. 덕분에 나중에 MongoDB(NoSQL)나 Redis 등으로 데이터 저장소가 변경되더라도, 기존의 코드를 수정하지 않고 동일한 메서드와 방식으로 개발할 수 있다.

### Spring Data JPA

Spring Data의 공통적인 기능에서 JPA의 유용한 부분이 추가된 기술이다. 스프링 데이터의 인터페이스를 상속받아 만든 JpaReposiory 인터페이스로 JPA를 더 편리하게 사용하는 메서드를 제공한다.

```java
// extends JpaRepository<엔티티 클래스명, PK 타입>
public interface MemberRepository extends JpaRepository<Member, Long> {
    // 아무것도 안 적어도 됨
}
```

이렇게 적어놓으면 스프링 부트가 애플리케이션 실행 시점에 자동으로 Proxy 객체를 생성해서 주입해준다. 즉 MyBatis처럼 DAO 구현체를 일일이 만들 필요가 없어지는 것이다..!

## 3. 기본 메서드와 쿼리 메서드

### 기본 메서드

`JpaRepository`를 상속받으면, 스프링 데이터 JPA가 자동으로 구현해주는 주요 메서드들이다.

#### ① 저장 (Save)

MyBatis와 가장 다른 점은 **Insert와 Update 메서드가 따로 나눠져 있지 않다**는 것이다.

| 메서드 | 설명 | 동작 원리 |
| --- | --- | --- |
| **`save(entity)`** | 단건 저장 | **ID가 없으면** → `INSERT`<br><br>**ID가 있으면** → `UPDATE` (덮어쓰기) |
| **`saveAll(entities)`** | 多건 저장 (Batch) | `List<Member>` 같은 컬렉션을 넣으면, 내부적으로 루프를 돌며 다 저장함 |

#### ② 조회 (Find)


| 메서드 | 설명 | 동작 원리 |
| --- | --- | --- |
| **`findById(id)`** | PK로 단건 조회 | `SELECT * FROM ... WHERE id = ?` |
| **`findAll()`** | 전체 목록 조회 | `SELECT * FROM ...` |
| **`findAllById(ids)`** | **여러 PK로 동시 조회** | `SELECT * FROM ... WHERE id IN (?, ?, ?)`<br>*(MyBatis에서 `<foreach>` 돌리던 바로 그거)* |
| **`findAll(Sort)`** | 정렬해서 조회 | `SELECT * ... ORDER BY name DESC` |

#### ③ 삭제 (Delete)


| 메서드 | 설명 | 동작 원리 |
| --- | --- | --- |
| **`delete(entity)`** | 객체를 넣어 삭제 | 해당 엔티티를 조회 후 삭제 |
| **`deleteById(id)`** | **PK 값으로 삭제** | `DELETE FROM ... WHERE id = ?` |
| **`deleteAll(entities)`** | 여러 개 동시 삭제 | 리스트에 있는 것들 싹 삭제 |
| **`deleteAll()`** | **전체 삭제** (위험!) | 테이블 데이터 초기화 (`DELETE FROM ...`) |

#### ④ 카운트 및 존재 확인

| 메서드 | 설명 | 동작 원리 |
| --- | --- | --- |
| **`count()`** | 전체 개수 반환 (long) | `SELECT COUNT(*) FROM ...` |
| **`existsById(id)`** | 데이터 존재 여부 (boolean) | `SELECT COUNT(*) > 0 ...` |

### 쿼리 메서드

메서드 이름만 잘 지으면 스프링이 그 이름을 분석해서 자동으로 JPQL(SQL)을 만들어준다.

규칙은
`find + (엔티티명) + By + (변수명)` 순서로 작성한다. (엔티티명 생략 가능)
그리고 이를 레포지토리 인터페이스에 메서드 시그니처만 추가하면 끝이다.

문법은 다음과 같다.

#### ① 기본 조회

이름(username)이 같은 회원을 찾고 싶다.

```java
List<Member> findByUsername(String username);
```
이 코드는

```sql
SELECT * FROM member WHERE username = ?
```

을 자동 생성한다.

#### ② 조건 연산

이름이 "Kim"이면서, 나이가 20살 이상인 사람을 찾고 싶다.

```java
List<Member> findByUsernameAndAgeGreaterThan(String username, int age);
```
이 코드는

```sql
SELECT * FROM member WHERE username = ? AND age > ?
```

을 자동 생성한다.


#### ③ 그 외 자주 쓰는 패턴들

| 키워드 | 메서드 예시 | SQL 변환 |
| --- | --- | --- |
| **Like** | `findByNameLike` | `... WHERE name LIKE ?` |
| **Containing** | `findByNameContaining` | `... WHERE name LIKE %?%` (검색 기능에 사용) |
| **GreaterThan** | `findByAgeGreaterThan` | `... WHERE age > ?` |
| **Between** | `findByAgeBetween` | `... WHERE age BETWEEN ? AND ?` |
| **OrderBy** | `findByAgeOrderByNameDesc` | `... WHERE age = ? ORDER BY name DESC` |
| **Exists** | `existsByName` | `SELECT count(*) > 0 ...` (존재 여부 T/F 반환) |

MyBatis는 Mapper 인터페이스에 메서드 선언하고.. XML 파일에 SQL문 작성하고... 오타라도 나면 런타임 에러 발생해서 불편했는데, Spring Data JPA는 인터페이스에 딱 한 줄만 작성하면 끝이라 굉장히 편하다.

단, 조건이 많아지면
```java
List<Member> findByUsernameAndAgeGreaterThanAndAddressCityEqualsAndActiveTrue(String username, int age, String city);
```
이런 식으로 메서드 이름이 길어지는 문제가 발생한다. 또한 복잡한 조인 쿼리는 이름만으로 해결하기가 어려운데 이를 해결할 수 있는 방법이 바로 **`@Query`** 어노테이션이다.

## 4. `@Query` 어노테이션

내가 쿼리를 직접 짜고 싶을 때 인터페이스 메서드 바로 위에 쿼리를 적는 방식이다. SQL도 비슷하게 생겼지만, 테이블이 아닌 **엔티티 객체**를 대상으로 쿼리를 날리는 것이 특징이다.

### 기본 사용법

```java
public interface MemberRepository extends JpaRepository<Member, Long> {

    // 메서드 이름은 내 마음대로 짧게 지을 수 있다.
    // :username 처럼 파라미터를 바인딩한다.
    @Query("select m from Member m where m.username = :username and m.age > :age")
    List<Member> findUserCustom(@Param("username") String username, @Param("age") int age);
}
```

* `select *` 대신 `select m`(엔티티 별칭)을 사용한다.
* `from member`(테이블명) 대신 `from Member`(클래스명)을 사용한다.

### 원하는 값만 가져오고 싶다면?

JPA는 기본적으로 엔티티 전체를 조회한다. 하지만 화면에 일부만 뿌려주고 싶다면 아래와 같이 DTO를 가져와서 사용할 수 있다.

```java
@Query("select new com.example.dto.MemberDto(m.username, m.age) from Member m")
List<MemberDto> findMemberDto();
```

그러나
`com.example.dto....` 이런 식으로 문자열로 적으면 유지보수가 힘들기 때문에 보통은 일단 다 가져오고 코드 상으로 추려내는 방식을 많이 사용하고, 초대형 데이터를 가져오거나 통계 쿼리의 경우에는 위 방식을 사용한다.

> 💡 실무에서는 **QueryDSL**을 많이 사용한다고 한다. 복잡한 조회 및 동적 쿼리를 짜거나 컴파일 체크를 하는데 큰 장점이 있는 방법이다!

## 5. 마치며

지금까지 Spring Data JPA가 무엇이고, 어떤 메서드가 있는지, 그리고 커스텀하게 작성하고 싶을 때는 어떻게 할 수 있는지에 대해 알아보았다.

사실 이게 끝이 아니다. 그래서 다음 포스트에서는 연관관계 및 페이징, Auditing에 대해 작성하고 JPA 학습을 마무리지으려 한다.