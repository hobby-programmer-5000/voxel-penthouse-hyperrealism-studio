# V5.2 Optical, BVH Ray-Tracing, Optimization & Anti-Flicker — Crossref-Verified Academic References (APA 7th)

본 문서는 스카이 펜트하우스 & 복셀 디오라마 스튜디오(V5.2)의 물리 기반 광학·시공간 안정화 엔진(`05_verification_and_scripts/v5_modules/hyperreal_optics_v5.js`, `hyperreal_assets_v5.js`), 광학 심층 보고서(`02_reports/architectural-pbr-pathtracing-engineering-report.html`), 최적화 보고서(`02_reports/webgl2-bvh-optimization-research-report.html`), 플리커 제거·재투영 보고서(`02_reports/temporal-antiflicker-and-reprojection-report.html`)에 적용된 핵심 그래픽스 원전 논문 11편을 APA 제7판 규격과 Crossref DOI 메타데이터 기준으로 대조·검증한 레퍼런스 명세다.

## 수식 및 모듈별 원전 매핑

1. **렌더링 적분 방정식 및 몬테카를로 경로 분해:** 표면 복사휘도 적분과 반해상도 1-바운스 간접광 분리는 Kajiya (1986)의 렌더링 방정식을 따른다.
2. **미세면(Microfacet) 정반사 BRDF 및 유전체 프레넬:** 모든 비금속·금속 마감재의 직접광 반사는 Cook과 Torrance (1982)의 미세면 반사 모델과 Walter 등 (2007)의 GGX 법선 분포 함수(`PMREMGenerator` 환경광 필터링 포함)를 결합해 계산한다.
3. **선형 변환 코사인(LTC) 다각형 면광원 적분:** 커튼월 개구부와 주방 펜던트의 직사각형 면광원 정반사는 Heitz 등 (2016)의 `64×64` 실수형 LTC 역행렬 구면 클리핑 수식을 사용한다.
4. **태양 원반 소프트 반그림자(Penumbra):** 태양 각반경(`r = 0.042`) 샘플링을 활용한 거리 비례 접촉 경화 반그림자는 Fernando (2005)의 PCSS 원리를 하드웨어 BVH 광선 교차로 구현했다.
5. **시공간 분산 유도 디노이징 및 체커보드 채널 복원(SVGF):** 공간 체커보드 간접광·그림자 광선의 경계 보존 필터링과 초기 프레임 광역 아-트루스 스무딩은 Schied 등 (2017)의 시공간 분산 유도 가중치 구조를 채택했다.
6. **표면적 휴리스틱(SAH) 및 고속 BVH 분할 최적화:** 정적 씬 초기 로드의 최적 광선 교차 비용 분할은 MacDonald와 Booth (1990)의 표면적 휴리스틱을 따르며, 가구 이동 직후의 저지연 계층 갱신과 정적·동적 버퍼 분리는 Wald (2007)의 고속 BVH 구축 원리를 적용했다.
7. **3차원 깊이 재투영 및 YCoCg 분산 클리핑 시간축 안티앨리어싱(TAA):** 카메라 회전·줌·이동 중의 이력 역투영 검증과 분산 상자 클리핑(`mean ± gamma * sigma`)은 Yang 등 (2020)의 시간축 슈퍼샘플링 체계에 기반해 설계했다.
8. **비정규화 법선 분산 다중 밉맵 거칠기 보정:** 원거리 오크·칼라카타·부클레 법선맵의 서브픽셀 정반사 반짝임 억제는 Toksvig (2005)의 평균 법선 길이 분산 수식과 Olano와 Baker (2010)의 선형 공분산 법선 필터링 원리를 결합해 10단계 커스텀 밉맵 피라미드로 사전 베이킹했다.

## References

1. Cook, R. L., & Torrance, K. E. (1982). A reflectance model for computer graphics. *ACM Transactions on Graphics*, *1*(1), 7–24. https://doi.org/10.1145/357290.357293
2. Fernando, R. (2005). Percentage-closer soft shadows. *ACM SIGGRAPH 2005 Sketches*. https://doi.org/10.1145/1187112.1187153
3. Heitz, E., Dupuy, J., Hill, S., & Neubelt, D. (2016). Real-time polygonal-light shading with linearly transformed cosines. *ACM Transactions on Graphics*, *35*(4), 1–8. https://doi.org/10.1145/2897824.2925895
4. Kajiya, J. T. (1986). The rendering equation. *Proceedings of the 13th Annual Conference on Computer Graphics and Interactive Techniques*, 143–150. https://doi.org/10.1145/15922.15902
5. MacDonald, J. D., & Booth, K. S. (1990). Heuristics for ray tracing using space subdivision. *The Visual Computer*, *6*(3), 153–166. https://doi.org/10.1007/BF01911006
6. Olano, M., & Baker, D. (2010). LEAN mapping. *Proceedings of the 2010 ACM SIGGRAPH Symposium on Interactive 3D Graphics and Games*, 181–188. https://doi.org/10.1145/1730804.1730834
7. Schied, C., Kaplanyan, A., Wyman, C., Patney, A., Chaitanya, C. R. A., Burgess, J., Liu, S., Dachsbacher, C., Lefohn, A., & Salvi, M. (2017). Spatiotemporal variance-guided filtering: Real-time reconstruction for path-traced global illumination. *Proceedings of High Performance Graphics*, 1–12. https://doi.org/10.1145/3105762.3105770
8. Toksvig, M. (2005). Mipmapping normal maps. *Journal of Graphics Tools*, *10*(3), 65–71. https://doi.org/10.1080/2151237X.2005.10129203
9. Wald, I. (2007). On fast construction of SAH-based bounding volume hierarchies. *2007 IEEE Symposium on Interactive Ray Tracing*, 33–40. https://doi.org/10.1109/RT.2007.4342588
10. Walter, B., Marschner, S. R., Li, H., & Torrance, K. E. (2007). Microfacet models for refraction through rough surfaces. *Proceedings of the 18th Eurographics Conference on Rendering Techniques*, 195–206. https://doi.org/10.2312/EGWR/EGSR07/195-206
11. Yang, L., Liu, S., & Salvi, M. (2020). A survey of temporal antialiasing techniques. *Computer Graphics Forum*, *39*(2), 607–621. https://doi.org/10.1111/cgf.14018
