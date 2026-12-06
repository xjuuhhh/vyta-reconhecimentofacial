const btnAtivarCamera = document.getElementById('btn-ativar-camera');
const videoFeed = document.getElementById('video-feed');
const cameraPlaceholder = document.getElementById('camera-placeholder');
const btnConsultar = document.getElementById('btn-consultar');
const painelLateral = document.getElementById('painel-lateral');
const divResultado = document.getElementById('resultado-validacao');
const canvasCaptura = document.getElementById('canvas-captura');

let cameraAtiva = false;

// 1. Ligar a webcam
btnAtivarCamera.addEventListener('click', async () => {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true });
        videoFeed.srcObject = stream;
        videoFeed.style.display = 'block';
        cameraPlaceholder.style.display = 'none';
        btnAtivarCamera.textContent = 'Câmara Ativa';
        btnAtivarCamera.disabled = true;
        btnAtivarCamera.style.backgroundColor = '#4caf50';
        cameraAtiva = true;
    } catch (error) {
        mostrarMensagem('Não foi possível aceder à câmara. Verifique as permissões do navegador.', 'erro');
        console.error(error);
    }
});

// 2. Consultar paciente: envia o quadro para o servidor, que faz o reconhecimento real
btnConsultar.addEventListener('click', async () => {
    if (!cameraAtiva) {
        mostrarMensagem('Por favor, ligue a câmara antes de consultar o paciente.', 'erro');
        return;
    }

    // Captura um quadro no canvas oculto
    const ctx = canvasCaptura.getContext('2d');
    canvasCaptura.width = videoFeed.videoWidth || 640;
    canvasCaptura.height = videoFeed.videoHeight || 480;
    ctx.drawImage(videoFeed, 0, 0, canvasCaptura.width, canvasCaptura.height);
    const imagem = canvasCaptura.toDataURL('image/jpeg', 0.9);

    // Esconde dados de uma consulta anterior e mostra "carregando"
    painelLateral.classList.add('painel-oculto');
    btnConsultar.disabled = true;
    btnConsultar.textContent = 'Analisando...';
    mostrarMensagem('Comparando com os cadastros...', 'sucesso');

    try {
        const resposta = await fetch('/reconhecer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ imagem })
        });
        const resultado = await resposta.json();

        if (resultado.status === 'liberado') {
            const p = resultado.paciente;
            document.getElementById('dado-nome').textContent = p.nome;
            document.getElementById('dado-cpf').textContent = p.cpf;
            document.getElementById('dado-id').textContent = p.id;
            document.getElementById('dado-medico').textContent = p.medico;
            document.getElementById('dado-convenio').textContent = p.convenio;
            document.getElementById('dado-datahora').textContent = resultado.datahora;

            painelLateral.classList.remove('painel-oculto');
            mostrarMensagem(`Paciente <strong>${p.nome}</strong> identificado com sucesso!`, 'sucesso');
        } else if (resultado.status === 'negado') {
            // Nenhum dado é exibido
            mostrarMensagem('Cadastro não encontrado. <strong>Acesso negado.</strong>', 'erro');
        } else {
            mostrarMensagem(resultado.mensagem || 'Não foi possível processar a imagem.', 'erro');
        }
    } catch (error) {
        console.error(error);
        mostrarMensagem('Servidor indisponível. Execute <strong>python app.py</strong> e acesse http://localhost:5000', 'erro');
    } finally {
        btnConsultar.disabled = false;
        btnConsultar.textContent = 'Consultar Paciente';
    }
});

function mostrarMensagem(texto, tipo) {
    divResultado.className = `mensagem-oculta ${tipo}`;
    divResultado.innerHTML = texto;
}
