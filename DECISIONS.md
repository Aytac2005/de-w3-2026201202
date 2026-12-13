\# Qərar jurnalı



\## Qərar 1. Fakt cədvəlinin dənəvərliyi



\*\*Seçim:\*\* bir sətir = bir üzvün bir filialda, bir gündə bir məşqə etdiyi bir ziyarət (hadisə səviyyəsi).



\*\*Rədd edilən alternativ:\*\* aylıq və ya günlük aqreqat (filial + ay üzrə cəm).



\*\*Səbəb:\*\* aqreqatdan hər zaman hadisə səviyyəsinə qayıtmaq olmur. Hadisə səviyyəsində isə hər hansı aqreqat (filial, ay, məşq, üzv) alına bilər. Məsələn top-3 məşq, SCD2 üzrə filial gəliri və heç vaxt istifadə olunmamış məşqlər yalnız detal səviyyəsindən hesablana bilir. 25 000 sətir kiçik həcmdir və saxlama problemi yaratmır.



\## Qərar 2. Surroqat açar



\*\*Seçim:\*\* `dim\_person.person\_key` (surroqat açar), `person\_id` isə təbii (biznes) açar kimi saxlanılır. Fakt cədvəli `person\_key`-ə bağlanır.



\*\*Rədd edilən alternativ:\*\* birbaşa `person\_id`-ni açar kimi istifadə etmək.



\*\*Səbəb:\*\* SCD tip 2-də eyni üzvün bir neçə versiyası olur (məsələn üzv 31 üçün 2 sətir), ona görə `person\_id` unikal deyil. Surroqat açar hər versiyanı fərqləndirir və fakt sətri ziyarət gününə uyğun versiyaya bağlanır. Eyni zamanda mənbə sistemin açarları dəyişərsə, anbar sxemi dəyişmir.



\## Qərar 3. SCD növü



\*\*Seçim:\*\* `dim\_person` üçün SCD tip 2 (`valid\_from`, `valid\_to`, `is\_current`).



\*\*Rədd edilən alternativ:\*\* SCD tip 1 (köhnə dəyəri üzərinə yazmaq).



\*\*Səbəb:\*\* tip 1-də üzv filial dəyişəndə bütün keçmiş ziyarətlər yeni filiala yazılır və tarixi filial hesabatları təhrif olunur. Praktikada bunu ölçdüm: 5e sorğusunda filiallar arasında gəlir fərqləri -1677.10, -11112.49 və 12789.59 oldu (cəmi 0). Tip 2 bu tarixçəni qoruyur. Qiyməti: əlavə sətirlər (842 əvəzinə 800) və daha mürəkkəb yükləmə, bu isə qəbul edilən kompromisdir.

