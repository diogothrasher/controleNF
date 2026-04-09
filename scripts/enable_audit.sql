-- Auditoria por triggers (PostgreSQL)
CREATE TABLE IF NOT EXISTS historico_alteracao (
    id SERIAL PRIMARY KEY,
    tabela_afetada VARCHAR(100) NOT NULL,
    campo_afetado VARCHAR(100) NOT NULL,
    id_registro INTEGER NOT NULL,
    valor_anterior TEXT,
    valor_novo TEXT,
    data_alteracao TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    id_usuario INTEGER NOT NULL
);

CREATE OR REPLACE FUNCTION fn_auditoria_generica()
RETURNS TRIGGER AS $$
DECLARE
    campo TEXT;
BEGIN
    FOR campo IN
        SELECT column_name
        FROM information_schema.columns
        WHERE table_name = TG_TABLE_NAME
    LOOP
        IF (OLD)::jsonb ->> campo IS DISTINCT FROM (NEW)::jsonb ->> campo THEN
            INSERT INTO historico_alteracao (
                tabela_afetada,
                campo_afetado,
                id_registro,
                valor_anterior,
                valor_novo,
                id_usuario
            ) VALUES (
                TG_TABLE_NAME,
                campo,
                OLD.id,
                (OLD)::jsonb ->> campo,
                (NEW)::jsonb ->> campo,
                current_setting('app.usuario_id')::INTEGER
            );
        END IF;
    END LOOP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Triggers principais
CREATE TRIGGER trg_audit_nota_fiscal AFTER UPDATE ON documentos_notafiscal FOR EACH ROW EXECUTE FUNCTION fn_auditoria_generica();
CREATE TRIGGER trg_audit_ticket AFTER UPDATE ON documentos_ticket FOR EACH ROW EXECUTE FUNCTION fn_auditoria_generica();
CREATE TRIGGER trg_audit_movimentacao AFTER UPDATE ON documentos_movimentacao FOR EACH ROW EXECUTE FUNCTION fn_auditoria_generica();
CREATE TRIGGER trg_audit_fornecedor AFTER UPDATE ON cadastros_fornecedor FOR EACH ROW EXECUTE FUNCTION fn_auditoria_generica();
CREATE TRIGGER trg_audit_empenho AFTER UPDATE ON cadastros_empenho FOR EACH ROW EXECUTE FUNCTION fn_auditoria_generica();
CREATE TRIGGER trg_audit_despesa AFTER UPDATE ON cadastros_despesa FOR EACH ROW EXECUTE FUNCTION fn_auditoria_generica();
CREATE TRIGGER trg_audit_controle AFTER UPDATE ON controle_controleinterno FOR EACH ROW EXECUTE FUNCTION fn_auditoria_generica();
