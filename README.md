# Проект по курсу "Технологии сборки и развертывания ПО"

*Still in development*.

Перед прочтением всего ужаса далее сначала нужно установить плагин для Terraform, который позволяет использовать `libvirt` в качестве бэкенда запуска виртуальных машин.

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

Тяжёлая инструкция, которая потом будет расписана почему так всё печально:

1. Скачать образ Ubuntu 24.04 Server:

    ```bash
    ./DownloadCloudImg.sh
    ```

2. Изменить размер диска образа:

    ```bash
    ./ResizeCloudImg.sh
    ```

3. Сгенерировать SSH ключи для ВМ'ок (нужно для будущего Ansible и для удаленного SSH-подключения):

    ```bash
    ./GenerateKeys.sh
    ```

4. Создать локальное хранилище для виртуальных дисков:

    ```bash
    ./CreatePool.sh
    ```

5. Инициализация Terraform:

    ```bash
    ./TerraformInit.sh
    ```

6. Развертывание и подъём ВМ'ок Terraform:

    ```bash
    ./TerraformApply.sh
    ```

7. Полезная утилита для ожидания окончания работы `cloud-init`:

    ```bash
    ./WaitCloudInit.sh
    ```

8. Для удаления ВМ'ок:

    ```bash
    ./KillVMs.sh
    ```

9. Для удаления локальной сети Terraform инфраструктуры:

    ```bash
    ./KillNet.sh
    ```

10. Для удаления локального хранилища виртуальных дисков:

    ```bash
    ./KillPool.sh
    ```

11. Для удаления сгенерированных SSH ключей:

    ```bash
    ./DeleteKeys.sh
    ```

12. Для очистки от файлов инфрастуктуры Terraform:

    ```bash
    ./TerraformCleanUp.sh
    ```

