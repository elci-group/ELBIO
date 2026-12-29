# ELBIO-T083-V01 — ELBIO-T083-V01-Honeybee-CT-Candidate-V2.blend

Canonical variant IDs: ELBIO-T083-V01

Exact SHA256: b93c415e1b3e2493598db00ef3accfb5398c2308f598ee6e8e861aa0624b1ed5

Bytes: 20334348

Status: candidate/HOLD; not production-qualified.

Licence and provenance: ETAIN scientific source and derivative CC BY 4.0, Felipe Oliveira Ribas et al. Utrecht University, DOI10.24416/UU01-VAOS2I; optical references separate PD/CC BY2/CC BY4; see archive credits.

# ELBIO T083-V01 • Western honeybee | source-geometry art candidate

**HOLD, staged and isolated.** Genuine externally processed scientific micro-CT surface from one preserved adult *Apis mellifera*. This is not a model of a specific East London individual, not a measured live flight posture, not a verified worker/sex/caste/subspecies identification, and not an admitted game asset.

## Source and permission

* Felipe Oliveira Ribas, Menno van de Meerakker, Maria Bouga, Antonios Tsagkarakis, Fani Hatjina, Menelaos Stavrinides, Androulla Varnava, Juerg Froehlich, Marco Zahner, Zoi Thanou, Niels Bijl, Giovanni Costa, Kemal Sumser, Margarethus Paulides, Anke Huss and Arno Thielens. **ETAIN insect models**, Utrecht University Yoda; DOI [10.24416/UU01-VAOS2I](https://doi.org/10.24416/UU01-VAOS2I), [public dataset](https://public.yoda.uu.nl/dgk/UU01/VAOS2I.html); [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Model-specific metadata: classified by Ellen Danneels, Ghent University, October 2022; adult preserved in 70% ethanol; post-processed by Felipe Ribas from micro-CT; published 28 March 2024. Source file name `original/Stream 1/Honey_bee(Apis_mellifera)/Apis_mellifera.stl` is exactly pinned in the publisher's public manifest at 51,091,784 bytes / SHA-256 `9a1ce371dacf42a1edb49915a8ad1b8948232de14be6174897383961b03fa059`; third-party download matches. Original processed STL is monochrome and not the substantially larger raw CT mesh. Sample table E1/E2 has a distinct preparation record; specimen identity linkage is not established.
* **Separate optical references**: Bernie Kohl's [2009 live worker photograph](https://commons.wikimedia.org/wiki/File:AD2009Aug08_Apis_mellifera_02.jpg), public domain (subspecies *A. mellifera carnica*; not inferred for CT donor); maxson.erin's [female specimen #0039 dorsal photograph](https://commons.wikimedia.org/wiki/File:Apis_mellifera_F_(13632828544).jpg), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/); Flocci Nivis's [2023 live honeybee photograph](https://commons.wikimedia.org/wiki/File:20230430_Apis_mellifera_02.jpg), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Actual photographs are preserved as evidence; no background or pin photograph texture copied onto the mesh. Art colors are documented proposals derived from source-image region medians, not reflectance measurements, same-specimen coloration, or transferred photogrammetry.
* London Wildlife Trust [London's springtime bees](https://www.wildlondon.org.uk/blog/londons-springtime-bees) supports regional presence. ELBIO registry T083 is the existing scoped taxon; no exact colony/individual/gps location is claimed. 

## Adaptation

Exact source geometry is reduced by QEM with independent nearest-surface sample distances in original numerical units. Orientation is a right-handed rotation and translation only; a nominal conversion of one raw STL unit to one millimetre is used because the source does not document units. Neither scanner voxel size nor the preserved source pose validates the exact metric specimen size. Model remains an editable surface mesh, with every triangle mapped to a metric UV and an explicitly hashed TexMat role. Source-rooted hair geometry and art optical palette are separate from the CT shape; anatomical masks are approximate, not biological tissue segmentation. No body shape invented to make a flying or standing pose. No hidden internal anatomy or motion qualification. No live posture, rigging, wing stroke, behavioral or age migration is admitted.

The seven page optical proposal is an isolated copy of the historical bank. Native RUGID supports only opaque surrogate rendering of the membrane; a body-only run omits those faces. It is not a proof of physically accurate wing transmission. Blender previews use a translucent BSDF, not claimed to be native optics.

**License:** modifications and derived candidate model under CC BY 4.0. Give the above credit with redistribution, link the original source and license, disclose changes. Included source photographs retain their individually indicated licenses. Existing historical RUGID/TexMat assets and source code remain under their existing project terms; not relicensed here. No game bank or production installation mutation.

## Actual final V2 verification

`ELBIO-T083-V01-Honeybee-CT-Candidate-V2.blend` is the sole current physical candidate. The included `...Candidate.blend` is the exact historical V1 checkpoint needed to rerun the V2 workflow; it is NOT a second variant/model. The raw donor and original V1 are immutable. Independent `prove-geometry-preserved.py` reopened both Blender files and established byte-identical source vertex positions, face indices and UV coordinates, and existing V1 hair geometry/UVs. V2 corrected 16,128 provisional source-face role assignments, corrected overexposed macro studio illumination, darkened the rendered eye pigmentation, and added 1,500 actual donor-surface-rooted art hairs (42,548 triangles). Total master: 479,257 nondegenerate TexMat-bound triangles, including 245,221 actual reduced CT surface and 234,036 authored setae triangles. All 1,437,771 metric UV corners finite and nondegenerate. Original imported surface had 222 boundary edges; final reduced surface has 57 boundary edges and 55 face-free edges. QEM did not make it watertight; no biological reconstruction of missing or hidden surfaces. The two setae meshes individually have only two-face edges. Source-to-reduced and reduced-to-source nearest-surface counts and quantiles in `bee-build.json` use 8,733 and 4,021 actual sampled points in unlabeled original source units; maxima 0.000659 and 0.000617, respectively (not a continuous worst-case error or metric-certified measurement). Raw donor unchanged, exact license bytes and publisher manifest match. 

Actual native isolated final RUGID/Luminar A/B repeatability at 960×540: full opaque-membrane surrogate submitted 475,896 raster triangles, 39,421 visible non-background pixels and 12,175 changed pixels, 90,086 TexMat shaded samples; alternate without all membrane-tagged faces submitted 399,590 raster triangles, 35,917 visible and 10,799 changed pixels, 81,254 samples. Both raw PPM pairs SHA-identical on repeat, Luminar-off samples zero. Native binary bank check matches 525 retained page/mip comparisons, 28,672 authored base texels, 25,921 independent wrapped samples and rejects invalid CRC. Native visual proof remains opaque (not measured wings) and camera-only 30× coordinate display scale. No live motion, exact measured size or production integration; no SOTA admission. The native stream is regenerated exactly by `BEE_QA_OUT=final-qa blender -b ELBIO-T083-V01-Honeybee-CT-Candidate-V2.blend --python-exit-code 3 --python audit-bee.py`, with its expected SHA recorded in final audit. Native stream is deliberately not duplicated in the bundle to reduce size; original donor and actual final Blender are included. Actual native raw PPMs and repeat hashes are in the archive. The historical RUGID source and unmodified 85-page base bank referenced by the probe are existing project materials, not distributed under the specimen CC BY license; the isolated bank is included.

## Reproduction

`python palette.py`; `python cook-optics.py` (requires the exact pinned historical 85-page source bank); `BEE_RENDER=0 blender -b --python-exit-code 3 --python build-bee.py` creates an initial candidate from the genuine donor; the archive includes the exact V1 byte-identical checkpoint expected by `blender -b ELBIO-T083-V01-Honeybee-CT-Candidate.blend --python-exit-code 3 --python refine-boundaries.py`. Save results into a new work directory, preserving the supplied masters. `blender -b --python-exit-code 3 --python prove-geometry-preserved.py`; then use the final audit command above. Compile the isolated native source against the exact prior `native-overlay` headers (`g++ -std=gnu++17 -O2 -pthread -ffunction-sections -fdata-sections -Wl,--gc-sections -I <prior-native-overlay> bee-native-probe.cpp -lz -o bee-native-probe`), set `TEEF_TEXMAT=1 TEEF_TEXMAT_BANK=<isolated-bank-path>`, run `bee-native-probe final-qa/bee-native.tri 1` for opaque surrogate or `... 0` for body-only. Keep resulting pairs separate. The CRC-negative file can be regenerated by `cook-optics.py` and bank checker compiled against the same headers. No project integration or bank replacement is required or authorized.


Attribution 4.0 International

=======================================================================

Creative Commons Corporation ("Creative Commons") is not a law firm and
does not provide legal services or legal advice. Distribution of
Creative Commons public licenses does not create a lawyer-client or
other relationship. Creative Commons makes its licenses and related
information available on an "as-is" basis. Creative Commons gives no
warranties regarding its licenses, any material licensed under their
terms and conditions, or any related information. Creative Commons
disclaims all liability for damages resulting from their use to the
fullest extent possible.

Using Creative Commons Public Licenses

Creative Commons public licenses provide a standard set of terms and
conditions that creators and other rights holders may use to share
original works of authorship and other material subject to copyright
and certain other rights specified in the public license below. The
following considerations are for informational purposes only, are not
exhaustive, and do not form part of our licenses.

     Considerations for licensors: Our public licenses are
     intended for use by those authorized to give the public
     permission to use material in ways otherwise restricted by
     copyright and certain other rights. Our licenses are
     irrevocable. Licensors should read and understand the terms
     and conditions of the license they choose before applying it.
     Licensors should also secure all rights necessary before
     applying our licenses so that the public can reuse the
     material as expected. Licensors should clearly mark any
     material not subject to the license. This includes other CC-
     licensed material, or material used under an exception or
     limitation to copyright. More considerations for licensors:
	wiki.creativecommons.org/Considerations_for_licensors

     Considerations for the public: By using one of our public
     licenses, a licensor grants the public permission to use the
     licensed material under specified terms and conditions. If
     the licensor's permission is not necessary for any reason--for
     example, because of any applicable exception or limitation to
     copyright--then that use is not regulated by the license. Our
     licenses grant only permissions under copyright and certain
     other rights that a licensor has authority to grant. Use of
     the licensed material may still be restricted for other
     reasons, including because others have copyright or other
     rights in the material. A licensor may make special requests,
     such as asking that all changes be marked or described.
     Although not required by our licenses, you are encouraged to
     respect those requests where reasonable. More_considerations
     for the public:
	wiki.creativecommons.org/Considerations_for_licensees

=======================================================================

Creative Commons Attribution 4.0 International Public License

By exercising the Licensed Rights (defined below), You accept and agree
to be bound by the terms and conditions of this Creative Commons
Attribution 4.0 International Public License ("Public License"). To the
extent this Public License may be interpreted as a contract, You are
granted the Licensed Rights in consideration of Your acceptance of
these terms and conditions, and the Licensor grants You such rights in
consideration of benefits the Licensor receives from making the
Licensed Material available under these terms and conditions.


Section 1 -- Definitions.

  a. Adapted Material means material subject to Copyright and Similar
     Rights that is derived from or based upon the Licensed Material
     and in which the Licensed Material is translated, altered,
     arranged, transformed, or otherwise modified in a manner requiring
     permission under the Copyright and Similar Rights held by the
     Licensor. For purposes of this Public License, where the Licensed
     Material is a musical work, performance, or sound recording,
     Adapted Material is always produced where the Licensed Material is
     synched in timed relation with a moving image.

  b. Adapter's License means the license You apply to Your Copyright
     and Similar Rights in Your contributions to Adapted Material in
     accordance with the terms and conditions of this Public License.

  c. Copyright and Similar Rights means copyright and/or similar rights
     closely related to copyright including, without limitation,
     performance, broadcast, sound recording, and Sui Generis Database
     Rights, without regard to how the rights are labeled or
     categorized. For purposes of this Public License, the rights
     specified in Section 2(b)(1)-(2) are not Copyright and Similar
     Rights.

  d. Effective Technological Measures means those measures that, in the
     absence of proper authority, may not be circumvented under laws
     fulfilling obligations under Article 11 of the WIPO Copyright
     Treaty adopted on December 20, 1996, and/or similar international
     agreements.

  e. Exceptions and Limitations means fair use, fair dealing, and/or
     any other exception or limitation to Copyright and Similar Rights
     that applies to Your use of the Licensed Material.

  f. Licensed Material means the artistic or literary work, database,
     or other material to which the Licensor applied this Public
     License.

  g. Licensed Rights means the rights granted to You subject to the
     terms and conditions of this Public License, which are limited to
     all Copyright and Similar Rights that apply to Your use of the
     Licensed Material and that the Licensor has authority to license.

  h. Licensor means the individual(s) or entity(ies) granting rights
     under this Public License.

  i. Share means to provide material to the public by any means or
     process that requires permission under the Licensed Rights, such
     as reproduction, public display, public performance, distribution,
     dissemination, communication, or importation, and to make material
     available to the public including in ways that members of the
     public may access the material from a place and at a time
     individually chosen by them.

  j. Sui Generis Database Rights means rights other than copyright
     resulting from Directive 96/9/EC of the European Parliament and of
     the Council of 11 March 1996 on the legal protection of databases,
     as amended and/or succeeded, as well as other essentially
     equivalent rights anywhere in the world.

  k. You means the individual or entity exercising the Licensed Rights
     under this Public License. Your has a corresponding meaning.


Section 2 -- Scope.

  a. License grant.

       1. Subject to the terms and conditions of this Public License,
          the Licensor hereby grants You a worldwide, royalty-free,
          non-sublicensable, non-exclusive, irrevocable license to
          exercise the Licensed Rights in the Licensed Material to:

            a. reproduce and Share the Licensed Material, in whole or
               in part; and

            b. produce, reproduce, and Share Adapted Material.

       2. Exceptions and Limitations. For the avoidance of doubt, where
          Exceptions and Limitations apply to Your use, this Public
          License does not apply, and You do not need to comply with
          its terms and conditions.

       3. Term. The term of this Public License is specified in Section
          6(a).

       4. Media and formats; technical modifications allowed. The
          Licensor authorizes You to exercise the Licensed Rights in
          all media and formats whether now known or hereafter created,
          and to make technical modifications necessary to do so. The
          Licensor waives and/or agrees not to assert any right or
          authority to forbid You from making technical modifications
          necessary to exercise the Licensed Rights, including
          technical modifications necessary to circumvent Effective
          Technological Measures. For purposes of this Public License,
          simply making modifications authorized by this Section 2(a)
          (4) never produces Adapted Material.

       5. Downstream recipients.

            a. Offer from the Licensor -- Licensed Material. Every
               recipient of the Licensed Material automatically
               receives an offer from the Licensor to exercise the
               Licensed Rights under the terms and conditions of this
               Public License.

            b. No downstream restrictions. You may not offer or impose
               any additional or different terms or conditions on, or
               apply any Effective Technological Measures to, the
               Licensed Material if doing so restricts exercise of the
               Licensed Rights by any recipient of the Licensed
               Material.

       6. No endorsement. Nothing in this Public License constitutes or
          may be construed as permission to assert or imply that You
          are, or that Your use of the Licensed Material is, connected
          with, or sponsored, endorsed, or granted official status by,
          the Licensor or others designated to receive attribution as
          provided in Section 3(a)(1)(A)(i).

  b. Other rights.

       1. Moral rights, such as the right of integrity, are not
          licensed under this Public License, nor are publicity,
          privacy, and/or other similar personality rights; however, to
          the extent possible, the Licensor waives and/or agrees not to
          assert any such rights held by the Licensor to the limited
          extent necessary to allow You to exercise the Licensed
          Rights, but not otherwise.

       2. Patent and trademark rights are not licensed under this
          Public License.

       3. To the extent possible, the Licensor waives any right to
          collect royalties from You for the exercise of the Licensed
          Rights, whether directly or through a collecting society
          under any voluntary or waivable statutory or compulsory
          licensing scheme. In all other cases the Licensor expressly
          reserves any right to collect such royalties.


Section 3 -- License Conditions.

Your exercise of the Licensed Rights is expressly made subject to the
following conditions.

  a. Attribution.

       1. If You Share the Licensed Material (including in modified
          form), You must:

            a. retain the following if it is supplied by the Licensor
               with the Licensed Material:

                 i. identification of the creator(s) of the Licensed
                    Material and any others designated to receive
                    attribution, in any reasonable manner requested by
                    the Licensor (including by pseudonym if
                    designated);

                ii. a copyright notice;

               iii. a notice that refers to this Public License;

                iv. a notice that refers to the disclaimer of
                    warranties;

                 v. a URI or hyperlink to the Licensed Material to the
                    extent reasonably practicable;

            b. indicate if You modified the Licensed Material and
               retain an indication of any previous modifications; and

            c. indicate the Licensed Material is licensed under this
               Public License, and include the text of, or the URI or
               hyperlink to, this Public License.

       2. You may satisfy the conditions in Section 3(a)(1) in any
          reasonable manner based on the medium, means, and context in
          which You Share the Licensed Material. For example, it may be
          reasonable to satisfy the conditions by providing a URI or
          hyperlink to a resource that includes the required
          information.

       3. If requested by the Licensor, You must remove any of the
          information required by Section 3(a)(1)(A) to the extent
          reasonably practicable.

       4. If You Share Adapted Material You produce, the Adapter's
          License You apply must not prevent recipients of the Adapted
          Material from complying with this Public License.


Section 4 -- Sui Generis Database Rights.

Where the Licensed Rights include Sui Generis Database Rights that
apply to Your use of the Licensed Material:

  a. for the avoidance of doubt, Section 2(a)(1) grants You the right
     to extract, reuse, reproduce, and Share all or a substantial
     portion of the contents of the database;

  b. if You include all or a substantial portion of the database
     contents in a database in which You have Sui Generis Database
     Rights, then the database in which You have Sui Generis Database
     Rights (but not its individual contents) is Adapted Material; and

  c. You must comply with the conditions in Section 3(a) if You Share
     all or a substantial portion of the contents of the database.

For the avoidance of doubt, this Section 4 supplements and does not
replace Your obligations under this Public License where the Licensed
Rights include other Copyright and Similar Rights.


Section 5 -- Disclaimer of Warranties and Limitation of Liability.

  a. UNLESS OTHERWISE SEPARATELY UNDERTAKEN BY THE LICENSOR, TO THE
     EXTENT POSSIBLE, THE LICENSOR OFFERS THE LICENSED MATERIAL AS-IS
     AND AS-AVAILABLE, AND MAKES NO REPRESENTATIONS OR WARRANTIES OF
     ANY KIND CONCERNING THE LICENSED MATERIAL, WHETHER EXPRESS,
     IMPLIED, STATUTORY, OR OTHER. THIS INCLUDES, WITHOUT LIMITATION,
     WARRANTIES OF TITLE, MERCHANTABILITY, FITNESS FOR A PARTICULAR
     PURPOSE, NON-INFRINGEMENT, ABSENCE OF LATENT OR OTHER DEFECTS,
     ACCURACY, OR THE PRESENCE OR ABSENCE OF ERRORS, WHETHER OR NOT
     KNOWN OR DISCOVERABLE. WHERE DISCLAIMERS OF WARRANTIES ARE NOT
     ALLOWED IN FULL OR IN PART, THIS DISCLAIMER MAY NOT APPLY TO YOU.

  b. TO THE EXTENT POSSIBLE, IN NO EVENT WILL THE LICENSOR BE LIABLE
     TO YOU ON ANY LEGAL THEORY (INCLUDING, WITHOUT LIMITATION,
     NEGLIGENCE) OR OTHERWISE FOR ANY DIRECT, SPECIAL, INDIRECT,
     INCIDENTAL, CONSEQUENTIAL, PUNITIVE, EXEMPLARY, OR OTHER LOSSES,
     COSTS, EXPENSES, OR DAMAGES ARISING OUT OF THIS PUBLIC LICENSE OR
     USE OF THE LICENSED MATERIAL, EVEN IF THE LICENSOR HAS BEEN
     ADVISED OF THE POSSIBILITY OF SUCH LOSSES, COSTS, EXPENSES, OR
     DAMAGES. WHERE A LIMITATION OF LIABILITY IS NOT ALLOWED IN FULL OR
     IN PART, THIS LIMITATION MAY NOT APPLY TO YOU.

  c. The disclaimer of warranties and limitation of liability provided
     above shall be interpreted in a manner that, to the extent
     possible, most closely approximates an absolute disclaimer and
     waiver of all liability.


Section 6 -- Term and Termination.

  a. This Public License applies for the term of the Copyright and
     Similar Rights licensed here. However, if You fail to comply with
     this Public License, then Your rights under this Public License
     terminate automatically.

  b. Where Your right to use the Licensed Material has terminated under
     Section 6(a), it reinstates:

       1. automatically as of the date the violation is cured, provided
          it is cured within 30 days of Your discovery of the
          violation; or

       2. upon express reinstatement by the Licensor.

     For the avoidance of doubt, this Section 6(b) does not affect any
     right the Licensor may have to seek remedies for Your violations
     of this Public License.

  c. For the avoidance of doubt, the Licensor may also offer the
     Licensed Material under separate terms or conditions or stop
     distributing the Licensed Material at any time; however, doing so
     will not terminate this Public License.

  d. Sections 1, 5, 6, 7, and 8 survive termination of this Public
     License.


Section 7 -- Other Terms and Conditions.

  a. The Licensor shall not be bound by any additional or different
     terms or conditions communicated by You unless expressly agreed.

  b. Any arrangements, understandings, or agreements regarding the
     Licensed Material not stated herein are separate from and
     independent of the terms and conditions of this Public License.


Section 8 -- Interpretation.

  a. For the avoidance of doubt, this Public License does not, and
     shall not be interpreted to, reduce, limit, restrict, or impose
     conditions on any use of the Licensed Material that could lawfully
     be made without permission under this Public License.

  b. To the extent possible, if any provision of this Public License is
     deemed unenforceable, it shall be automatically reformed to the
     minimum extent necessary to make it enforceable. If the provision
     cannot be reformed, it shall be severed from this Public License
     without affecting the enforceability of the remaining terms and
     conditions.

  c. No term or condition of this Public License will be waived and no
     failure to comply consented to unless expressly agreed to by the
     Licensor.

  d. Nothing in this Public License constitutes or may be interpreted
     as a limitation upon, or waiver of, any privileges and immunities
     that apply to the Licensor or You, including from the legal
     processes of any jurisdiction or authority.


=======================================================================

Creative Commons is not a party to its public
licenses. Notwithstanding, Creative Commons may elect to apply one of
its public licenses to material it publishes and in those instances
will be considered the "Licensor." The text of the Creative Commons
public licenses is dedicated to the public domain under the CC0 Public
Domain Dedication. Except for the limited purpose of indicating that
material is shared under a Creative Commons public license or as
otherwise permitted by the Creative Commons policies published at
creativecommons.org/policies, Creative Commons does not authorize the
use of the trademark "Creative Commons" or any other trademark or logo
of Creative Commons without its prior written consent including,
without limitation, in connection with any unauthorized modifications
to any of its public licenses or any other arrangements,
understandings, or agreements concerning use of licensed material. For
the avoidance of doubt, this paragraph does not form part of the
public licenses.

Creative Commons may be contacted at creativecommons.org.
