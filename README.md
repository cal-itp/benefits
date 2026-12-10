# Repository Coverage

[Full report](https://htmlpreview.github.io/?https://github.com/cal-itp/benefits/blob/python-coverage-comment-action-data/htmlcov/index.html)

| Name                                                                                     |    Stmts |     Miss |   Branch |   BrPart |   Cover |   Missing |
|----------------------------------------------------------------------------------------- | -------: | -------: | -------: | -------: | ------: | --------: |
| benefits/\_\_init\_\_.py                                                                 |        6 |        2 |        0 |        0 |     67% |       5-7 |
| benefits/admin.py                                                                        |       38 |        1 |        6 |        2 |     93% |57-\>78, 61 |
| benefits/apps.py                                                                         |        3 |        0 |        0 |        0 |    100% |           |
| benefits/core/\_\_init\_\_.py                                                            |        0 |        0 |        0 |        0 |    100% |           |
| benefits/core/admin/\_\_init\_\_.py                                                      |        6 |        0 |        0 |        0 |    100% |           |
| benefits/core/admin/common.py                                                            |        6 |        0 |        0 |        0 |    100% |           |
| benefits/core/admin/enrollment.py                                                        |       56 |        0 |       16 |        2 |     97% |50-\>52, 52-\>56 |
| benefits/core/admin/forms.py                                                             |       18 |        0 |        2 |        0 |    100% |           |
| benefits/core/admin/mixins.py                                                            |       50 |        0 |        4 |        0 |    100% |           |
| benefits/core/admin/transit.py                                                           |       26 |        0 |        8 |        0 |    100% |           |
| benefits/core/admin/users.py                                                             |       50 |        0 |       10 |        0 |    100% |           |
| benefits/core/admin/views.py                                                             |       26 |        0 |        0 |        0 |    100% |           |
| benefits/core/analytics.py                                                               |       99 |       20 |       18 |        3 |     72% |138-140, 145, 151-173, 184 |
| benefits/core/apps.py                                                                    |       16 |        0 |        2 |        1 |     94% | 31-\>exit |
| benefits/core/context\_processors.py                                                     |       57 |        7 |       12 |        3 |     83% |28-\>31, 63-71, 78, 128 |
| benefits/core/forms.py                                                                   |       24 |        0 |        4 |        0 |    100% |           |
| benefits/core/management/commands/\_\_init\_\_.py                                        |        0 |        0 |        0 |        0 |    100% |           |
| benefits/core/management/commands/ensure\_db.py                                          |      183 |        4 |       42 |        5 |     96% |73, 87-89, 99, 103-\>exit, 203-\>exit, 230-\>232, 306-\>310 |
| benefits/core/middleware.py                                                              |       95 |       12 |       24 |        3 |     86% |37-38, 45-50, 57-58, 77-\>82, 104-105, 132 |
| benefits/core/mixins.py                                                                  |       49 |        2 |       10 |        0 |     97% |     75-76 |
| benefits/core/models/\_\_init\_\_.py                                                     |        4 |        0 |        0 |        0 |    100% |           |
| benefits/core/models/common.py                                                           |       52 |        2 |       14 |        0 |     97% |     91-92 |
| benefits/core/models/enrollment.py                                                       |      134 |        3 |       12 |        3 |     96% |193, 201, 224 |
| benefits/core/models/transit.py                                                          |      161 |        0 |       30 |        1 |     99% | 270-\>281 |
| benefits/core/recaptcha.py                                                               |       13 |        5 |        4 |        1 |     53% |     24-30 |
| benefits/core/session.py                                                                 |      156 |        3 |       40 |        0 |     98% |     62-64 |
| benefits/core/templatetags/\_\_init\_\_.py                                               |        0 |        0 |        0 |        0 |    100% |           |
| benefits/core/templatetags/benefits\_languages.py                                        |        6 |        0 |        0 |        0 |    100% |           |
| benefits/core/translation.py                                                             |        5 |        0 |        0 |        0 |    100% |           |
| benefits/core/urls.py                                                                    |       27 |        0 |        2 |        0 |    100% |           |
| benefits/core/views.py                                                                   |      100 |        8 |        8 |        1 |     90% |111, 121, 135-137, 148-239 |
| benefits/core/widgets.py                                                                 |       30 |        4 |        8 |        0 |     84% |     56-61 |
| benefits/eligibility/\_\_init\_\_.py                                                     |        0 |        0 |        0 |        0 |    100% |           |
| benefits/eligibility/analytics.py                                                        |       27 |        4 |        2 |        1 |     83% |23, 41-\>exit, 47, 57, 62 |
| benefits/eligibility/apps.py                                                             |        5 |        0 |        0 |        0 |    100% |           |
| benefits/eligibility/forms.py                                                            |       85 |        0 |       14 |        2 |     98% |106-\>108, 108-\>112 |
| benefits/eligibility/urls.py                                                             |        5 |        0 |        0 |        0 |    100% |           |
| benefits/eligibility/verify.py                                                           |       12 |        0 |        4 |        0 |    100% |           |
| benefits/eligibility/views.py                                                            |      123 |        3 |       16 |        0 |     96% |     77-79 |
| benefits/enrollment/\_\_init\_\_.py                                                      |        0 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment/analytics.py                                                         |       30 |        0 |       12 |        1 |     98% | 25-\>exit |
| benefits/enrollment/api.py                                                               |       16 |        0 |        6 |        0 |    100% |           |
| benefits/enrollment/apps.py                                                              |       21 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment/enrollment.py                                                        |       73 |        0 |       22 |        1 |     99% |193-\>exit |
| benefits/enrollment/forms.py                                                             |       17 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment/registry.py                                                          |       21 |        1 |        8 |        1 |     93% |        30 |
| benefits/enrollment/urls.py                                                              |        5 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment/views.py                                                             |       98 |        0 |       10 |        0 |    100% |           |
| benefits/enrollment\_init/\_\_init\_\_.py                                                |        0 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_init/admin.py                                                       |        9 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_init/api.py                                                         |       84 |        0 |        8 |        0 |    100% |           |
| benefits/enrollment\_init/apps.py                                                        |       13 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_init/enrollment.py                                                  |       53 |        5 |       20 |        6 |     85% |31, 33-\>63, 36, 48-51, 74 |
| benefits/enrollment\_init/migrations/0001\_initial.py                                    |        8 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_init/migrations/0002\_initgroup.py                                  |        5 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_init/migrations/\_\_init\_\_.py                                     |        0 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_init/models.py                                                      |       32 |        0 |        4 |        0 |    100% |           |
| benefits/enrollment\_init/routes.py                                                      |       12 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_init/urls.py                                                        |        5 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_init/views.py                                                       |       46 |        0 |        2 |        0 |    100% |           |
| benefits/enrollment\_littlepay/\_\_init\_\_.py                                           |        0 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_littlepay/admin.py                                                  |        9 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_littlepay/apps.py                                                   |       10 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_littlepay/enrollment.py                                             |       75 |        0 |       24 |        1 |     99% | 131-\>130 |
| benefits/enrollment\_littlepay/migrations/0001\_initial.py                               |        8 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_littlepay/migrations/0002\_reassign\_littlepayconfig\_textfields.py |        4 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_littlepay/migrations/\_\_init\_\_.py                                |        0 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_littlepay/models.py                                                 |       37 |        1 |       10 |        1 |     96% |        50 |
| benefits/enrollment\_littlepay/routes.py                                                 |       15 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_littlepay/session.py                                                |       35 |        0 |        8 |        0 |    100% |           |
| benefits/enrollment\_littlepay/urls.py                                                   |        5 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_littlepay/views.py                                                  |       78 |        5 |       12 |        2 |     90% |38-\>51, 106-110 |
| benefits/enrollment\_switchio/\_\_init\_\_.py                                            |        0 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/admin.py                                                   |        9 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/api.py                                                     |      122 |        1 |       10 |        1 |     98% |       215 |
| benefits/enrollment\_switchio/apps.py                                                    |       10 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/enrollment.py                                              |      104 |        0 |       32 |        3 |     98% |99-\>102, 147-\>144, 218-\>217 |
| benefits/enrollment\_switchio/migrations/0001\_initial.py                                |        8 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/migrations/0002\_remove\_switchiogroup\_group\_id.py       |        4 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/migrations/0003\_remove\_switchioconfig\_global\_fields.py |        4 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/migrations/0004\_reassign\_switchioconfig\_textfields.py   |        4 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/migrations/\_\_init\_\_.py                                 |        0 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/models.py                                                  |       54 |        0 |        4 |        0 |    100% |           |
| benefits/enrollment\_switchio/routes.py                                                  |       15 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/session.py                                                 |       28 |        0 |        6 |        0 |    100% |           |
| benefits/enrollment\_switchio/urls.py                                                    |        5 |        0 |        0 |        0 |    100% |           |
| benefits/enrollment\_switchio/views.py                                                   |      115 |        0 |       28 |        2 |     99% |108-\>119, 116-\>119 |
| benefits/in\_person/\_\_init\_\_.py                                                      |        0 |        0 |        0 |        0 |    100% |           |
| benefits/in\_person/apps.py                                                              |        4 |        0 |        0 |        0 |    100% |           |
| benefits/in\_person/forms.py                                                             |       39 |        9 |        6 |        0 |     71% |     59-70 |
| benefits/in\_person/mixins.py                                                            |        7 |        0 |        0 |        0 |    100% |           |
| benefits/in\_person/urls.py                                                              |        9 |        0 |        0 |        0 |    100% |           |
| benefits/in\_person/views/\_\_init\_\_.py                                                |        7 |        0 |        0 |        0 |    100% |           |
| benefits/in\_person/views/core.py                                                        |        5 |        0 |        0 |        0 |    100% |           |
| benefits/in\_person/views/eligibility.py                                                 |       33 |        0 |        2 |        0 |    100% |           |
| benefits/in\_person/views/enrollment.py                                                  |       38 |        0 |        2 |        0 |    100% |           |
| benefits/in\_person/views/enrollment\_init.py                                            |       16 |        0 |        0 |        0 |    100% |           |
| benefits/in\_person/views/enrollment\_littlepay.py                                       |       20 |        0 |        0 |        0 |    100% |           |
| benefits/in\_person/views/enrollment\_switchio.py                                        |       34 |        1 |        4 |        1 |     95% |        53 |
| benefits/locale/\_\_init\_\_.py                                                          |        0 |        0 |        0 |        0 |    100% |           |
| benefits/locale/en/\_\_init\_\_.py                                                       |        0 |        0 |        0 |        0 |    100% |           |
| benefits/locale/en/formats.py                                                            |        1 |        0 |        0 |        0 |    100% |           |
| benefits/locale/es/\_\_init\_\_.py                                                       |        0 |        0 |        0 |        0 |    100% |           |
| benefits/locale/es/formats.py                                                            |        1 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/\_\_init\_\_.py                                         |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/admin.py                                                |        6 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/api.py                                                  |       22 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/apps.py                                                 |        4 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/forms.py                                                |       24 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/\_\_init\_\_.py                                  |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/en/\_\_init\_\_.py                               |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/es/\_\_init\_\_.py                               |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/hy/\_\_init\_\_.py                               |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/ja/\_\_init\_\_.py                               |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/ko/\_\_init\_\_.py                               |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/ru/\_\_init\_\_.py                               |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/th/\_\_init\_\_.py                               |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/vi/\_\_init\_\_.py                               |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/zh\_Hans/\_\_init\_\_.py                         |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/locale/zh\_Hant/\_\_init\_\_.py                         |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/migrations/0001\_initial.py                             |        7 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/migrations/\_\_init\_\_.py                              |        0 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/mixins.py                                               |       11 |        0 |        2 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/models.py                                               |       17 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/oauth.py                                                |       42 |       14 |        0 |        0 |     67% |19-21, 33-37, 41-45, 67-74, 78-81 |
| benefits/metro\_mobility\_wallet/session.py                                              |       20 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/urls.py                                                 |       12 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/views/\_\_init\_\_.py                                   |        5 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/views/eligibility.py                                    |       22 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/views/enrollment.py                                     |       49 |        0 |        6 |        1 |     98% |   25-\>29 |
| benefits/metro\_mobility\_wallet/views/errors.py                                         |        3 |        0 |        0 |        0 |    100% |           |
| benefits/metro\_mobility\_wallet/views/index.py                                          |       10 |        0 |        0 |        0 |    100% |           |
| benefits/oauth/\_\_init\_\_.py                                                           |        0 |        0 |        0 |        0 |    100% |           |
| benefits/oauth/analytics.py                                                              |       46 |        0 |        4 |        0 |    100% |           |
| benefits/oauth/apps.py                                                                   |        5 |        0 |        0 |        0 |    100% |           |
| benefits/oauth/hooks.py                                                                  |       60 |        0 |        2 |        0 |    100% |           |
| benefits/oauth/middleware.py                                                             |       23 |        0 |        6 |        0 |    100% |           |
| benefits/oauth/urls.py                                                                   |       12 |        0 |        0 |        0 |    100% |           |
| benefits/oauth/views.py                                                                  |        8 |        0 |        0 |        0 |    100% |           |
| benefits/routes.py                                                                       |       95 |        0 |        0 |        0 |    100% |           |
| benefits/secrets.py                                                                      |       48 |        8 |       10 |        1 |     81% |     90-99 |
| benefits/sentry.py                                                                       |       55 |       12 |       10 |        1 |     80% |16, 21-22, 27, 31-32, 60-61, 93-118 |
| benefits/settings.py                                                                     |      139 |       11 |       26 |       10 |     87% |112, 117-120, 144-\>149, 160-\>163, 183, 408, 418, 424, 433, 457-458 |
| benefits/urls.py                                                                         |       51 |       11 |       10 |        4 |     72% |46-\>49, 49-\>88, 63, 66, 69, 72, 75-77, 89-91, 94-\>106, 100-102 |
| benefits/views.py                                                                        |       33 |        0 |        0 |        0 |    100% |           |
| benefits/wsgi.py                                                                         |        4 |        4 |        0 |        0 |      0% |     10-16 |
| **TOTAL**                                                                                | **4106** |  **163** |  **628** |   **65** | **95%** |           |


## Setup coverage badge

Below are examples of the badges you can use in your main branch `README` file.

### Direct image

[![Coverage badge](https://raw.githubusercontent.com/cal-itp/benefits/python-coverage-comment-action-data/badge.svg)](https://htmlpreview.github.io/?https://github.com/cal-itp/benefits/blob/python-coverage-comment-action-data/htmlcov/index.html)

This is the one to use if your repository is private or if you don't want to customize anything.

### [Shields.io](https://shields.io) Json Endpoint

[![Coverage badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/cal-itp/benefits/python-coverage-comment-action-data/endpoint.json)](https://htmlpreview.github.io/?https://github.com/cal-itp/benefits/blob/python-coverage-comment-action-data/htmlcov/index.html)

Using this one will allow you to [customize](https://shields.io/endpoint) the look of your badge.
It won't work with private repositories. It won't be refreshed more than once per five minutes.

### [Shields.io](https://shields.io) Dynamic Badge

[![Coverage badge](https://img.shields.io/badge/dynamic/json?color=brightgreen&label=coverage&query=%24.message&url=https%3A%2F%2Fraw.githubusercontent.com%2Fcal-itp%2Fbenefits%2Fpython-coverage-comment-action-data%2Fendpoint.json)](https://htmlpreview.github.io/?https://github.com/cal-itp/benefits/blob/python-coverage-comment-action-data/htmlcov/index.html)

This one will always be the same color. It won't work for private repos. I'm not even sure why we included it.

## What is that?

This branch is part of the
[python-coverage-comment-action](https://github.com/marketplace/actions/python-coverage-comment)
GitHub Action. All the files in this branch are automatically generated and may be
overwritten at any moment.