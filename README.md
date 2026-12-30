# Проект по курсу "Технологии сборки и развертывания ПО"

Для начала вам нужно установить плагин для Terraform, который позволяет использовать `libvirt` в качестве провайдера запуска виртуальных машин.

```bash
readonly AUTHOR='dmacvicar'
readonly VERSION='0.8.3'
readonly PLATFORM='linux_amd64'
readonly BASENAME='terraform-provider-libvirt'
readonly ARCHIVE_BASENAME="${BASENAME}_${VERSION}_${PLATFORM}"
readonly ARCHIVE="${ARCHIVE_BASENAME}.zip"
readonly PLUGIN_DIR=~/.terraform.d/plugins/registry.terraform.io/${AUTHOR}/libvirt/${VERSION}/${PLATFORM}/
wget https://github.com/${AUTHOR}/${BASENAME}/releases/download/v${VERSION}/${ARCHIVE}
unzip ${ARCHIVE} -d ${ARCHIVE_BASENAME}
mkdir -p ${PLUGIN_DIR}
cp ${ARCHIVE_BASENAME}/${BASENAME}_v${VERSION} ${PLUGIN_DIR}/${BASENAME}
```

"Быстрый" старт:

```bash
make # или: make all
```

Что сделается? Если вкратце, то

1. Скачается образ Ubuntu Server 24.04.
2. Поднимутся две виртуальные машины в QEMU/KVM.
3. На них установятся k3s (один - *Control Plane*, второй - как агент), на машину, которая исполняет роль *Control Plane*, будет установлены также Grafan, Prometheus для дашбордов.
4. Деплой приложения. Веб-приложение при деплое **скачивается** из Docker-библиотеки. В проекте был настроен [CI/CD](./.github/workflows/BuildPushApplication.yml) для сборки и публикации двух образов (*backend* и *frontend* приложения).

Адрес ВМ, исполняющий роль *Control Plane*, который мы обзовём как `<control-plane-IP>`, будет находиться в группе `[devops_project_control]` в файле [`Ansible/inventories/hosts.ini`](./Ansible/inventories/hosts.ini).

Адрес приложения будет: `http://<control-plane-IP>:30080`.

Адрес Grafana будет: `http://<control-plane-IP>:30300`.

Чуть побольше подробностей представлено:

* [`Application`](./Application/) - про веб-приложение (там же - скриншоты приложения).
* [`Ansible`](./Ansible/) - про k3s, Grafana и Prometheus (там же - скриншоты дашбордов).

Что где хранится ещё?

* [`K8s`](./K8s/) - правила деплоя для k8s, в данном случае, для [веб-приложения](./Ansible/)
* [`Keys`](./Keys/) - сгенерированные при подъёме двух ВМ SSH-ключи для подключения (для последующего применения ansible)
* [`Pool`](./Pool/) - место под хранилище QCOW2 дисков поднятых двух ВМ
* [`Scripts`](./Scripts/) - технические скрипты (которые используются в [`Makefile`](./Makefile))
* [`Terraform`](./Terraform/) - описание инфраструктуры для двух ВМ
