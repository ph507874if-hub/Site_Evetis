CREATE DATABASE site_de_eventos;

USE site_de_eventos;

CREATE TABLE usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha VARCHAR(255) NOT NULL,
    telefone VARCHAR(20),
    data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE categorias_eventos (
    id_categoria INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL UNIQUE,
    descricao TEXT,
    data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE eventos (
    id_evento INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    descricao TEXT,
    id_categoria INT NOT NULL,
    data_evento DATETIME NOT NULL,
    localizacao VARCHAR(200) NOT NULL,
    status ENUM('Concluido','Pendente','Cancelado') NOT NULL DEFAULT 'Pendente',
    data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (id_categoria)
        REFERENCES categorias_eventos(id_categoria)
);

CREATE TABLE inscricoes (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    evento_id INT NOT NULL,
    status_do_usuario ENUM('Presente','Ausente') NOT NULL DEFAULT 'Ausente',
    data_hora DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id_usuario),

    FOREIGN KEY (evento_id)
        REFERENCES eventos(id_evento),

    INDEX idx_usuario (usuario_id),
    INDEX idx_evento (evento_id),
    INDEX idx_data (data_hora)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE certificados (
    id_certificado BIGINT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    evento_id INT NOT NULL,
    codigo_validacao VARCHAR(100) NOT NULL UNIQUE,
    data_emissao DATETIME DEFAULT CURRENT_TIMESTAMP,
    arquivo VARCHAR(255),

    FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id_usuario),

    FOREIGN KEY (evento_id)
        REFERENCES eventos(id_evento),

    INDEX idx_usuario (usuario_id),
    INDEX idx_evento (evento_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

DELIMITER //

CREATE TRIGGER limite_inscricoes
BEFORE INSERT ON eventos
FOR EACH ROW
BEGIN
    DECLARE current_count INT;
    SELECT COUNT(*) INTO current_count FROM eventos;
    
    IF current_count >= 14 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Maximo de Inscrições Alcancado!';
    END IF;
END //

DELIMITER ;

select * from usuarios;
select * from eventos;
select * from categorias_eventos;
select * from inscricoes;
select * from certificados