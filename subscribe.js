// Feedback de inscrição dos forms do Buttondown (landing, about, archive).
//
// O Buttondown pede que o form poste direto no endpoint embed-subscribe (sem fetch),
// porque às vezes o assinante precisa passar por CAPTCHA ou corrigir o e-mail na
// resposta deles. Então: o form continua postando nativo, só que numa aba nova
// (target=_blank), e esta página troca o form por um aviso de "falta um passo".
// Sem JS, o form posta na mesma aba e o Buttondown mostra a página dele.
(function () {
  var forms = document.querySelectorAll('form.embeddable-buttondown-form');
  if (!forms.length) return;

  var css =
    '.sub-status{max-width:440px;margin:0 0 16px;padding:16px 18px;border:1px solid var(--green);' +
    'border-radius:10px;background:var(--bg-card);color:var(--text);font-family:var(--sans);' +
    'font-size:15px;line-height:1.5;text-align:left}' +
    '.sub-status.center{margin:0 auto 12px}' +
    '.sub-status-tag{font-family:var(--mono);font-size:12px;color:var(--green);letter-spacing:.5px;margin-bottom:6px}' +
    '.sub-status p{margin:0 0 6px}' +
    '.sub-status-hint{font-size:13px;color:var(--text-muted)}' +
    '.sub-status-reset{background:none;border:0;padding:0;margin-top:4px;color:var(--text-dim);' +
    'font-family:var(--mono);font-size:12px;text-decoration:underline;cursor:pointer}';
  var style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  forms.forEach(function (form) {
    // Campo do snippet oficial do Buttondown.
    if (!form.querySelector('input[name="embed"]')) {
      var embed = document.createElement('input');
      embed.type = 'hidden';
      embed.name = 'embed';
      embed.value = '1';
      form.appendChild(embed);
    }
    form.target = '_blank';
    form.rel = 'noopener';

    form.addEventListener('submit', function () {
      var input = form.querySelector('input[name="email"]');
      var email = input ? input.value.trim() : '';

      var box = el('div', 'sub-status');
      if (getComputedStyle(form).marginLeft === getComputedStyle(form).marginRight &&
          getComputedStyle(form).marginLeft !== '0px') {
        box.classList.add('center');
      }
      box.setAttribute('role', 'status');
      box.setAttribute('aria-live', 'polite');
      box.appendChild(el('div', 'sub-status-tag', '> inscrição recebida'));

      var main = el('p');
      main.appendChild(document.createTextNode('Falta um passo: a AYA mandou um e-mail de confirmação' +
        (email ? ' para ' : '.')));
      if (email) {
        main.appendChild(el('strong', '', email));
        main.appendChild(document.createTextNode('.'));
      }
      main.appendChild(document.createTextNode(' Clique no link dele para ativar a assinatura.'));
      box.appendChild(main);

      box.appendChild(el('p', 'sub-status-hint',
        'Não chegou em 2 minutos? Procure em Promoções ou no spam. ' +
        'Se a aba do Buttondown pedir uma verificação, conclua por lá.'));

      var reset = el('button', 'sub-status-reset', 'usar outro e-mail');
      reset.type = 'button';
      reset.addEventListener('click', function () {
        box.remove();
        form.style.display = '';
        if (input) { input.value = ''; input.focus(); }
      });
      box.appendChild(reset);

      // Esconde depois que o navegador já montou o envio.
      setTimeout(function () {
        form.style.display = 'none';
        form.parentNode.insertBefore(box, form.nextSibling);
      }, 0);
    });
  });
})();
