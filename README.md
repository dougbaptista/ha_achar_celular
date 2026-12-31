# Achar Celular para o Home Assistant

Faz o celular de alguém da casa **tocar alto, mesmo no silencioso**, com um botão no painel do Home Assistant. Achou, aperta **Parar**.

O toque sai pelo app oficial do Home Assistant no celular (notificação), então funciona em qualquer lugar em que o celular tenha internet, não só em casa.

## O que ele cria

- **Um dispositivo "Achar Celular"** com:
  - `select.achar_celular_celular`: escolhe qual celular procurar;
  - `button.achar_celular_tocar` e `button.achar_celular_parar`: tocam e param o celular escolhido.
- **Um dispositivo por celular**, com seus próprios botões Tocar e Parar.
- Opcional: um sensor de proximidade pelo sinal Bluetooth (BLE Transmitter, só para iPhone).

## Requisitos

- Home Assistant 2024.11 ou mais novo.
- O app do Home Assistant instalado no celular a procurar (Android ou iPhone), com notificações ligadas.
- Para a proximidade por Bluetooth (opcional): integração Bluetooth do Home Assistant funcionando e o app BLE Transmitter no iPhone.

## Instalação

### Pelo HACS (recomendado)

1. No HACS, abra o menu dos três pontinhos, **Repositórios personalizados**.
2. Cole `https://github.com/dougbaptista/ha_achar_celular`, escolha o tipo **Integração** e adicione.
3. Procure **Achar Celular**, baixe e **reinicie o Home Assistant**.

### À mão

Copie a pasta `custom_components/find_phone` deste repositório para `config/custom_components/` do seu Home Assistant e reinicie.

## Configuração

1. **Configurações > Dispositivos e serviços > Adicionar integração > Achar Celular**.
2. Dê um nome (por exemplo, "Celular do João"), escolha o serviço de notificação do app (`mobile_app_...`) e o sistema do celular.
3. Repita para cada celular que quiser poder achar.

## Colocando o cartão no painel

Em um dashboard: **Editar (lápis) > Adicionar cartão > Manual**, cole o conteúdo de [`cartao-achar-celular.yaml`](cartao-achar-celular.yaml) e salve:

```yaml
type: vertical-stack
cards:
  - type: tile
    entity: select.achar_celular_celular
    name: Celular a procurar
    icon: mdi:cellphone-search
    features:
      - type: select-options
  - type: grid
    columns: 2
    square: false
    cards:
      - type: tile
        entity: button.achar_celular_tocar
        name: Tocar
        icon: mdi:cellphone-sound
        tap_action:
          action: perform-action
          perform_action: button.press
          target:
            entity_id: button.achar_celular_tocar
      - type: tile
        entity: button.achar_celular_parar
        name: Parar
        icon: mdi:cellphone-off
        tap_action:
          action: perform-action
          perform_action: button.press
          target:
            entity_id: button.achar_celular_parar
```

Escolha o celular na lista, aperte **Tocar**, e ele toca por cerca de 40 segundos (repete a cada 6 segundos). **Parar** interrompe na hora.

## Como funciona

- **Android:** manda uma notificação de voz (`TTS`) no canal de alarme em volume máximo, que toca mesmo no silencioso.
- **iPhone:** manda uma notificação crítica com som, que também ignora o silencioso.

## Créditos e licença

Criado por [Douglas Baptista](https://dougsmarthome.com.br) (Doug Smart Home).
Licença [Apache 2.0](LICENSE). Se fizer fork ou redistribuir, mantenha o arquivo
[NOTICE](NOTICE) e indique que o projeto se baseia neste, com link para o original.
