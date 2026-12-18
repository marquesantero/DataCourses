# Contributing to DataCourses

Tell us where an explanation lost you, share a reproducible example, improve an exercise, or add a course. Please write in English. For the Portuguese editions, visit [Cursos](https://github.com/marquesantero/Cursos).

## Improve a course

- [Report an error](https://github.com/marquesantero/DataCourses/issues/new?template=course-error.yml). Include the file, section, expected result, and what happened. Replace private values with synthetic examples.
- [Suggest a change](https://github.com/marquesantero/DataCourses/issues/new?template=suggestion.yml). Describe what a learner is trying to do and where the current explanation falls short.
- For a small fix, open a pull request directly. For larger changes, discussing the approach first can save you work.

## Add a course

You can [propose a course](https://github.com/marquesantero/DataCourses/issues/new?template=new-course.yml) or submit finished material for review.

1. Create a short, lowercase folder name with hyphens, such as `analytics-with-sql/`.
2. Use the [course README template](.github/templates/course-readme.md) to explain who the course is for, what learners will build, and how to start.
3. Keep examples, data, labs, and solutions together. Link to them using relative paths. Credit third-party work and document the license or permission that allows redistribution.
4. Add a short description and a link to the [course catalog](README.md#course-catalog). Follow that link from a fresh checkout and confirm you can find the first lesson.
5. Explain how you tested the course and which steps require an account, special permissions, paid compute, or specific software.

## Submit a pull request

Fork the repository, create a branch from the current `main`, make the change, and open a pull request against `marquesantero/DataCourses:main`. Link related issues and describe any checks you could not run. Maintainers may use a branch in this repository.

## Check the learner experience

- Use the names learners will see in the UI and code. Explain where to run each example and how to tell whether it worked.
- Link to official documentation for version, edition, runtime, and permission requirements.
- Use synthetic or authorized data. Remove credentials, private URLs, workspace identifiers, and personal information from text, metadata, outputs, and attachments.
- Submit clean `.ipynb` notebooks with empty outputs and null execution counts. Put illustrative results in Markdown. Keep `.dbc` exports out of Git.
- Run affected examples, check the answers and links, and flag any changes that should also be considered for the Portuguese edition.

After staging new files with `git add`, run the same notebook check used for pull requests from the repository root.

```bash
python3 .github/scripts/check_material.py
```

See the [code of conduct](CODE_OF_CONDUCT.md) and [security policy](SECURITY.md).
